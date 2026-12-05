/*
 * PB629 Native Test - an InkView demo for the PocketBook Verse (PB629).
 *
 * Shows: text and graphics, touch, physical buttons, full and partial e-ink
 * refresh, filesystem access, Wi-Fi status, HTTP and HTTPS requests, JSON
 * parsing, persistent settings and a clean exit.
 *
 * Build with the official PocketBook SDK 6.10 for B288 (soft-float ARMv7).
 */

#include <arpa/inet.h>
#include <ifaddrs.h>
#include <netinet/in.h>
#include <pthread.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

#include <curl/curl.h>

#include "inkview.h"
#include "jsmn.h"

#define APP_NAME "PB629 Native Test"
#define APP_DIR "/mnt/ext1/applications/pb629-test"
#define SETTINGS APP_DIR "/settings.json"
#define CA_BUNDLE "/etc/ssl/certs/ca-certificates.crt"

#define MAX_TOKENS 512
#define MAX_BODY 8192

typedef struct {
    int runs;
    int taps;
    int keys;
    int full_refreshes;
    int partial_refreshes;
    int http_code;
    int https_code;
    int http_bytes;
    int https_bytes;
    char last_key[32];
    char json_title[96];
    char net_json_title[96];
    char last_touch[32];
} settings_t;

static settings_t cfg;
static ifont *font_big;
static ifont *font_body;
static ifont *font_small;

static int touch_x = -1;
static int touch_y = -1;
static int dirty_network = 0;

#define NET_IDLE 0
#define NET_RUNNING 1
#define NET_DONE 2
#define NET_FAILED 3
static volatile int net_state = NET_IDLE;
static int net_http_code = 0;
static int net_https_code = 0;
static int net_http_bytes = 0;
static int net_https_bytes = 0;
static char net_json_title[96];

/* ------------------------------------------------------------------ */
/* Small helpers                                                      */
/* ------------------------------------------------------------------ */

static int min_int(int a, int b) { return a < b ? a : b; }

static void copy_text(char *dst, size_t size, const char *src)
{
    if (size == 0)
        return;
    snprintf(dst, size, "%s", src ? src : "");
}

static void json_escape(const char *src, char *dst, size_t size)
{
    size_t j = 0;
    for (size_t i = 0; src[i] && j + 2 < size; i++) {
        unsigned char c = (unsigned char)src[i];
        if (c == '"' || c == '\\') {
            dst[j++] = '\\';
            dst[j++] = (char)c;
        } else if (c == '\n' || c == '\r') {
            dst[j++] = ' ';
        } else if (c >= 32) {
            dst[j++] = (char)c;
        }
    }
    dst[j] = 0;
}

/* ------------------------------------------------------------------ */
/* JSON: jsmn based flat and nested readers                           */
/* ------------------------------------------------------------------ */

static int token_eq(const char *js, jsmntok_t *tok, const char *text)
{
    int len = tok->end - tok->start;
    return tok->type == JSMN_STRING && (int)strlen(text) == len &&
           strncmp(js + tok->start, text, len) == 0;
}

static jsmntok_t *find_key(const char *js, jsmntok_t *tokens, int count,
                           const char *key)
{
    for (int i = 0; i < count - 1; i++) {
        if (tokens[i].type == JSMN_STRING && token_eq(js, &tokens[i], key)) {
            if (i + 1 < count)
                return &tokens[i + 1];
        }
    }
    return NULL;
}

static int json_int(const char *js, jsmntok_t *tokens, int count,
                    const char *key, int fallback)
{
    jsmntok_t *tok = find_key(js, tokens, count, key);
    if (!tok)
        return fallback;
    char buf[32];
    int len = min_int(tok->end - tok->start, (int)sizeof(buf) - 1);
    memcpy(buf, js + tok->start, len);
    buf[len] = 0;
    return atoi(buf);
}

static void json_string(const char *js, jsmntok_t *tokens, int count,
                        const char *key, char *out, size_t size)
{
    jsmntok_t *tok = find_key(js, tokens, count, key);
    if (!tok || tok->type != JSMN_STRING) {
        copy_text(out, size, "");
        return;
    }
    int len = min_int(tok->end - tok->start, (int)size - 1);
    memcpy(out, js + tok->start, len);
    out[len] = 0;
}

/* Find a dotted path such as "slideshow.title". */
static jsmntok_t *find_path(const char *js, jsmntok_t *tokens, int count,
                            const char *path)
{
    char work[128];
    copy_text(work, sizeof(work), path);
    jsmntok_t *scope = NULL;
    int scope_index = -1;
    char *part = strtok(work, ".");
    while (part) {
        jsmntok_t *found = NULL;
        if (scope_index < 0) {
            found = find_key(js, tokens, count, part);
        } else {
            int end = scope->end;
            int depth = scope->size;
            for (int i = scope_index + 1; i < count && depth > 0; i++) {
                if (tokens[i].type == JSMN_STRING && tokens[i].size > 0 &&
                    token_eq(js, &tokens[i], part)) {
                    found = &tokens[i + 1];
                    scope_index = i + 1;
                    break;
                }
                depth--;
                if (tokens[i].end > end)
                    break;
            }
        }
        if (!found)
            return NULL;
        scope = found;
        if (scope_index < 0) {
            for (int i = 0; i < count; i++) {
                if (&tokens[i] == found) {
                    scope_index = i;
                    break;
                }
            }
        }
        part = strtok(NULL, ".");
    }
    return scope;
}

static void json_path_string(const char *js, jsmntok_t *tokens, int count,
                             const char *path, char *out, size_t size)
{
    jsmntok_t *tok = find_path(js, tokens, count, path);
    if (!tok || tok->type != JSMN_STRING) {
        copy_text(out, size, "");
        return;
    }
    int len = min_int(tok->end - tok->start, (int)size - 1);
    memcpy(out, js + tok->start, len);
    out[len] = 0;
}

/* ------------------------------------------------------------------ */
/* Persistent settings                                                */
/* ------------------------------------------------------------------ */

static void settings_defaults(void)
{
    memset(&cfg, 0, sizeof(cfg));
    copy_text(cfg.last_key, sizeof(cfg.last_key), "none");
    copy_text(cfg.last_touch, sizeof(cfg.last_touch), "none");
}

static void settings_load(void)
{
    settings_defaults();
    FILE *f = fopen(SETTINGS, "rb");
    if (!f)
        return;
    char js[MAX_BODY];
    size_t n = fread(js, 1, sizeof(js) - 1, f);
    fclose(f);
    js[n] = 0;

    jsmn_parser parser;
    jsmntok_t tokens[MAX_TOKENS];
    jsmn_init(&parser);
    int count = jsmn_parse(&parser, js, n, tokens, MAX_TOKENS);
    if (count < 1)
        return;

    cfg.runs = json_int(js, tokens, count, "runs", 0);
    cfg.taps = json_int(js, tokens, count, "taps", 0);
    cfg.keys = json_int(js, tokens, count, "keys", 0);
    cfg.full_refreshes = json_int(js, tokens, count, "full_refreshes", 0);
    cfg.partial_refreshes = json_int(js, tokens, count, "partial_refreshes", 0);
    cfg.http_code = json_int(js, tokens, count, "http_code", 0);
    cfg.https_code = json_int(js, tokens, count, "https_code", 0);
    cfg.http_bytes = json_int(js, tokens, count, "http_bytes", 0);
    cfg.https_bytes = json_int(js, tokens, count, "https_bytes", 0);
    json_string(js, tokens, count, "last_key", cfg.last_key,
                sizeof(cfg.last_key));
    /* Read a real value from the settings JSON for the on-screen demo. */
    json_string(js, tokens, count, "app", cfg.json_title,
                sizeof(cfg.json_title));
    json_string(js, tokens, count, "last_touch", cfg.last_touch,
                sizeof(cfg.last_touch));
    if (sscanf(cfg.last_touch, "(%d,%d)", &touch_x, &touch_y) != 2) {
        touch_x = -1;
        touch_y = -1;
    }
}

static void settings_save(void)
{
    mkdir(APP_DIR, 0777);
    char path_tmp[128];
    snprintf(path_tmp, sizeof(path_tmp), "%s.tmp", SETTINGS);
    FILE *f = fopen(path_tmp, "wb");
    if (!f)
        return;

    char title[192];
    char net_title[192];
    json_escape(cfg.json_title, title, sizeof(title));
    json_escape(cfg.net_json_title, net_title, sizeof(net_title));

    fprintf(f,
            "{\n"
            "  \"app\": \"pb629-test\",\n"
            "  \"runs\": %d,\n"
            "  \"taps\": %d,\n"
            "  \"keys\": %d,\n"
            "  \"full_refreshes\": %d,\n"
            "  \"partial_refreshes\": %d,\n"
            "  \"http_code\": %d,\n"
            "  \"https_code\": %d,\n"
            "  \"http_bytes\": %d,\n"
            "  \"https_bytes\": %d,\n"
            "  \"last_key\": \"%s\",\n"
            "  \"last_touch\": \"%s\",\n"
            "  \"json_title\": \"%s\",\n"
            "  \"net_json_title\": \"%s\"\n"
            "}\n",
            cfg.runs, cfg.taps, cfg.keys, cfg.full_refreshes,
            cfg.partial_refreshes, cfg.http_code, cfg.https_code,
            cfg.http_bytes, cfg.https_bytes, cfg.last_key, cfg.last_touch,
            title, net_title);
    fclose(f);
    rename(path_tmp, SETTINGS);
}

/* ------------------------------------------------------------------ */
/* Wi-Fi and network                                                  */
/* ------------------------------------------------------------------ */

static void best_ip(char *out, size_t size)
{
    copy_text(out, size, "no address");
    struct ifaddrs *list = NULL;
    if (getifaddrs(&list) != 0)
        return;
    for (struct ifaddrs *ifa = list; ifa; ifa = ifa->ifa_next) {
        if (!ifa->ifa_addr || ifa->ifa_addr->sa_family != AF_INET)
            continue;
        if (strcmp(ifa->ifa_name, "wlan0") != 0 &&
            strcmp(ifa->ifa_name, "eth0") != 0)
            continue;
        char buf[INET_ADDRSTRLEN];
        struct sockaddr_in *sin = (struct sockaddr_in *)ifa->ifa_addr;
        if (inet_ntop(AF_INET, &sin->sin_addr, buf, sizeof(buf))) {
            snprintf(out, size, "%s (%s)", buf, ifa->ifa_name);
            break;
        }
    }
    freeifaddrs(list);
}

static int wifi_connected(void)
{
    int mask = QueryNetwork();
    if ((mask & NET_CONNECTED) == NET_CONNECTED)
        return 1;
    if (GetNetState() == CONNECTED)
        return 1;
    char ip[64];
    best_ip(ip, sizeof(ip));
    return strcmp(ip, "no address") != 0;
}

typedef struct {
    char *data;
    size_t size;
    size_t used;
} body_t;

static size_t curl_write(char *ptr, size_t size, size_t nmemb, void *userdata)
{
    body_t *body = (body_t *)userdata;
    size_t n = size * nmemb;
    if (body->used + n >= body->size)
        n = body->size - body->used - 1;
    memcpy(body->data + body->used, ptr, n);
    body->used += n;
    body->data[body->used] = 0;
    return size * nmemb;
}

static int fetch_url(const char *url, char *body, size_t body_size, int *bytes)
{
    CURL *curl = curl_easy_init();
    if (!curl)
        return 0;
    body_t sink = {body, body_size, 0};
    body[0] = 0;

    curl_easy_setopt(curl, CURLOPT_URL, url);
    curl_easy_setopt(curl, CURLOPT_FOLLOWLOCATION, 1L);
    curl_easy_setopt(curl, CURLOPT_CONNECTTIMEOUT, 10L);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 20L);
    curl_easy_setopt(curl, CURLOPT_USERAGENT, "pb629-native-test/1.0");
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, curl_write);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &sink);
    curl_easy_setopt(curl, CURLOPT_CAINFO, CA_BUNDLE);
    curl_easy_setopt(curl, CURLOPT_SSL_VERIFYPEER, 1L);
    curl_easy_setopt(curl, CURLOPT_SSL_VERIFYHOST, 2L);

    CURLcode rc = curl_easy_perform(curl);
    long code = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &code);
    curl_easy_cleanup(curl);
    if (bytes)
        *bytes = (int)sink.used;
    return rc == CURLE_OK ? (int)code : -(int)rc;
}

static void *network_worker(void *arg)
{
    (void)arg;
    char http_body[1024];
    char https_body[MAX_BODY];

    int http = fetch_url("http://example.com/", http_body, sizeof(http_body),
                         &net_http_bytes);
    int https = fetch_url("https://httpbin.org/json", https_body,
                          sizeof(https_body), &net_https_bytes);

    net_http_code = http;
    net_https_code = https;

    char parsed[96] = "";
    if (https > 0 && https_body[0]) {
        jsmn_parser parser;
        jsmntok_t tokens[MAX_TOKENS];
        jsmn_init(&parser);
        int count = jsmn_parse(&parser, https_body, strlen(https_body), tokens,
                               MAX_TOKENS);
        if (count > 0)
            json_path_string(https_body, tokens, count, "slideshow.author",
                             parsed, sizeof(parsed));
    }
    copy_text(net_json_title, sizeof(net_json_title), parsed);

    __atomic_store_n(&net_state, (http > 0 && https > 0) ? NET_DONE : NET_FAILED,
                     __ATOMIC_RELEASE);
    return NULL;
}

static void run_network_now(void)
{
    if (net_state == NET_RUNNING)
        return;
    if (!wifi_connected()) {
        int rc = NetConnect(NULL);
        if (rc != NET_OK) {
            net_state = NET_FAILED;
            net_http_code = 0;
            net_https_code = rc;
            copy_text(cfg.net_json_title, sizeof(cfg.net_json_title), "");
            settings_save();
            dirty_network = 1;
            return;
        }
    }
    net_state = NET_RUNNING;
    net_http_code = 0;
    net_https_code = 0;
    net_https_bytes = 0;
    net_http_bytes = 0;
    copy_text(net_json_title, sizeof(net_json_title), "");
    network_worker(NULL);
    cfg.http_code = net_http_code;
    cfg.https_code = net_https_code;
    cfg.http_bytes = net_http_bytes;
    cfg.https_bytes = net_https_bytes;
    copy_text(cfg.net_json_title, sizeof(cfg.net_json_title), net_json_title);
    settings_save();
    dirty_network = 1;
}

#define HEADER_H 58
#define INPUT_Y 72
#define INPUT_H 112
#define DISPLAY_Y 192
#define DISPLAY_H 76
#define STORE_Y 276
#define STORE_H 118
#define NET_Y 402
#define NET_H 170
#define DRAW_Y 580
#define DRAW_H 230
#define ACTION_Y 828
#define ACTION_H 62
#define FOOTER_Y 904

static void draw_refresh_counts(int y);
static void draw_network_area(void);

/* ------------------------------------------------------------------ */
/* Drawing                                                            */
/* ------------------------------------------------------------------ */

static void draw_refresh_counts(int y);

static void text_line(int x, int y, int w, const char *text, int font_size,
                      int color)
{
    SetFont(font_size >= 22 ? font_big : (font_size >= 17 ? font_body : font_small),
            color);
    DrawTextRect(x, y, w, font_size + 8, text, ALIGN_LEFT | VALIGN_TOP);
}

static void section_box(int y, int h)
{
    DrawRect(10, y, ScreenWidth() - 20, h, BLACK);
}

static void draw_book_icon(int x, int y, int w, int h)
{
    FillArea(x, y, w, h, WHITE);
    DrawRect(x, y, w, h, BLACK);
    DrawRect(x + 8, y + 8, w - 16, h - 16, BLACK);
    DrawLine(x + w / 2, y + 8, x + w / 2, y + h - 8, BLACK);
    for (int i = 0; i < 4; i++) {
        DrawLine(x + 16, y + 22 + i * 12, x + w / 2 - 10, y + 22 + i * 12, BLACK);
        DrawLine(x + w / 2 + 10, y + 22 + i * 12, x + w - 16, y + 22 + i * 12,
                 BLACK);
    }
    DrawLine(x + 22, y + 90, x + w - 22, y + 90, BLACK);
    DrawLine(x + 22, y + 96, x + w - 22, y + 96, BLACK);
}

static void draw_refresh_counts(int y)
{
    char line[160];
    snprintf(line, sizeof(line), "Full refresh: %d     Partial refresh: %d",
             cfg.full_refreshes, cfg.partial_refreshes);
    text_line(24, y, ScreenWidth() - 48, line, 17, BLACK);
}

static void draw_input_area(void)
{
    char line[160];
    FillArea(10, INPUT_Y, ScreenWidth() - 20, INPUT_H, WHITE);
    section_box(INPUT_Y, INPUT_H);

    snprintf(line, sizeof(line), "Touch: %d   last %s", cfg.taps, cfg.last_touch);
    text_line(24, INPUT_Y + 10, 430, line, 17, BLACK);
    text_line(24, INPUT_Y + 40,
              ScreenWidth() - 48,
              "Tap the panel. The marker shows the point in a small map.",
              14, DGRAY);
    snprintf(line, sizeof(line), "Button: %s   count %d", cfg.last_key, cfg.keys);
    text_line(24, INPUT_Y + 76, 430, line, 17, BLACK);

    /* Touch map. */
    int mx = ScreenWidth() - 210;
    int my = INPUT_Y + 16;
    int mw = 180;
    int mh = 78;
    DrawRect(mx, my, mw, mh, BLACK);
    if (touch_x >= 0) {
        int px = mx + 4 + (touch_x * (mw - 8)) / ScreenWidth();
        int py = my + 4 + (touch_y * (mh - 8)) / ScreenHeight();
        DrawLine(px, my + 2, px, my + mh - 2, BLACK);
        DrawLine(mx + 2, py, mx + mw - 2, py, BLACK);
        FillArea(px - 3, py - 3, 7, 7, BLACK);
    }
    text_line(mx, my + mh + 2, mw, "touch map", 14, DGRAY);
}

static void draw_storage_area(void)
{
    char line[256];
    FillArea(10, STORE_Y, ScreenWidth() - 20, STORE_H, WHITE);
    section_box(STORE_Y, STORE_H);
    text_line(24, STORE_Y + 8, 300, "STORAGE + JSON", 17, BLACK);

    text_line(24, STORE_Y + 36, ScreenWidth() - 48, SETTINGS, 14, DGRAY);
    snprintf(line, sizeof(line), "Runs: %d   Taps saved: %d   Keys: %d", cfg.runs,
             cfg.taps, cfg.keys);
    text_line(24, STORE_Y + 56, ScreenWidth() - 48, line, 17, BLACK);
    snprintf(line, sizeof(line),
             "Parsed from settings.json: \"%s\"",
             cfg.json_title[0] ? cfg.json_title : "(empty)");
    text_line(24, STORE_Y + 82, ScreenWidth() - 48, line, 14, BLACK);
}

static void draw_network_area(void)
{
    char line[256];
    char ip[64];
    FillArea(10, NET_Y, ScreenWidth() - 20, NET_H, WHITE);
    section_box(NET_Y, NET_H);
    text_line(24, NET_Y + 8, 300, "NETWORK", 17, BLACK);

    if (wifi_connected()) {
        best_ip(ip, sizeof(ip));
        snprintf(line, sizeof(line), "Wi-Fi: connected   %s   state %d mask 0x%04x",
                 ip, (int)GetNetState(), QueryNetwork());
    } else {
        snprintf(line, sizeof(line), "Wi-Fi: not connected   state %d mask 0x%04x",
                 (int)GetNetState(), QueryNetwork());
    }
    text_line(24, NET_Y + 34, ScreenWidth() - 48, line, 14, BLACK);

    int state = net_state;
    if (state == NET_RUNNING) {
        snprintf(line, sizeof(line), "HTTP/HTTPS: testing, please wait...");
    } else if (state == NET_DONE) {
        snprintf(line, sizeof(line),
                 "HTTP  example.com: %d, %d bytes   HTTPS httpbin.org: %d, %d bytes",
                 net_http_code, net_http_bytes, net_https_code, net_https_bytes);
    } else if (state == NET_FAILED) {
        snprintf(line, sizeof(line), "HTTP/HTTPS: failed (%d, %d)", net_http_code,
                 net_https_code);
    } else {
        snprintf(line, sizeof(line),
                 "HTTP/HTTPS: saved result HTTP %d, HTTPS %d", cfg.http_code,
                 cfg.https_code);
    }
    text_line(24, NET_Y + 64, ScreenWidth() - 48, line, 14, BLACK);

    snprintf(line, sizeof(line), "HTTPS JSON slideshow.author: \"%s\"",
             net_json_title[0] ? net_json_title
                               : (cfg.net_json_title[0] ? cfg.net_json_title
                                                        : "(not fetched)"));
    text_line(24, NET_Y + 90, ScreenWidth() - 48, line, 14, BLACK);
    text_line(24, NET_Y + 118, ScreenWidth() - 48,
              "Uses libcurl with CA bundle /etc/ssl/certs/ca-certificates.crt.",
              14, DGRAY);
}

static void draw_graphics_area(void)
{
    char line[128];
    FillArea(10, DRAW_Y, ScreenWidth() - 20, DRAW_H, WHITE);
    section_box(DRAW_Y, DRAW_H);
    text_line(24, DRAW_Y + 8, 300, "RENDERING", 17, BLACK);

    draw_book_icon(24, DRAW_Y + 40, 180, 140);

    text_line(230, DRAW_Y + 36, ScreenWidth() - 260,
              "InkView DrawRect, DrawLine, FillArea and DrawTextRect.", 14,
              BLACK);

    /* Grayscale ramp. */
    for (int i = 0; i < 8; i++) {
        int v = i * 255 / 7;
        FillArea(230 + i * 52, DRAW_Y + 72, 50, 42, (v << 16) | (v << 8) | v);
        DrawRect(230 + i * 52, DRAW_Y + 72, 50, 42, BLACK);
    }
    text_line(230, DRAW_Y + 122, ScreenWidth() - 260,
              "8-step gray ramp. The panel supports 16 gray levels.", 14, DGRAY);

    snprintf(line, sizeof(line), "Screen: %d x %d, model PB629",
             ScreenWidth(), ScreenHeight());
    text_line(230, DRAW_Y + 160, ScreenWidth() - 260, line, 14, BLACK);
}

static void draw_actions(void)
{
    FillArea(0, ACTION_Y, ScreenWidth(), ACTION_H + 40, WHITE);
    FillArea(10, ACTION_Y, 200, ACTION_H, BLACK);
    text_line(10, ACTION_Y + 18, 200, "EXIT", 22, WHITE);

    DrawRect(230, ACTION_Y, 240, ACTION_H, BLACK);
    text_line(230, ACTION_Y + 18, 240, "FULL REFRESH", 20, BLACK);

    FillArea(490, ACTION_Y, ScreenWidth() - 500, ACTION_H, BLACK);
    text_line(490, ACTION_Y + 18, ScreenWidth() - 500, "TEST HTTP", 20, WHITE);

    text_line(10, FOOTER_Y, ScreenWidth() - 20,
              "Buttons: PAGE PREV / PAGE NEXT / HOME update the key counter.",
              14, DGRAY);
    text_line(10, FOOTER_Y + 22, ScreenWidth() - 20,
              "Exit is clean: settings are saved and InkView closes.", 14, DGRAY);
}

static void draw_header(void)
{
    FillArea(0, 0, ScreenWidth(), HEADER_H, BLACK);
    SetFont(font_big, WHITE);
    DrawTextRect(18, 0, ScreenWidth() - 36, HEADER_H, APP_NAME,
                 ALIGN_LEFT | VALIGN_MIDDLE);
    SetFont(font_small, WHITE);
    DrawTextRect(18, 0, ScreenWidth() - 36, HEADER_H, "PB629", ALIGN_RIGHT |
                 VALIGN_MIDDLE);
}

static void draw_all(void)
{
    FillArea(0, 0, ScreenWidth(), ScreenHeight(), WHITE);
    draw_header();
    draw_input_area();
    text_line(24, DISPLAY_Y + 8, 300, "DISPLAY", 17, BLACK);
    section_box(DISPLAY_Y, DISPLAY_H);
    draw_refresh_counts(DISPLAY_Y + 36);
    draw_storage_area();
    draw_network_area();
    draw_graphics_area();
    draw_actions();
}

static void full_refresh(void)
{
    cfg.full_refreshes++;
    draw_all();
    FullUpdate();
}

static void partial_refresh_input(void)
{
    cfg.partial_refreshes++;
    draw_refresh_counts(DISPLAY_Y + 36);
    PartialUpdate(0, INPUT_Y, ScreenWidth(),
                  DISPLAY_Y + DISPLAY_H - INPUT_Y);
}

/* ------------------------------------------------------------------ */
/* Events                                                             */
/* ------------------------------------------------------------------ */

static const char *key_name(int key)
{
    switch (key) {
    case IV_KEY_PREV:
        return "PREV";
    case IV_KEY_NEXT:
        return "NEXT";
    case IV_KEY_HOME:
        return "HOME";
    case IV_KEY_BACK:
        return "BACK";
    case IV_KEY_OK:
        return "OK";
    case IV_KEY_MENU:
        return "MENU";
    case IV_KEY_UP:
        return "UP";
    case IV_KEY_DOWN:
        return "DOWN";
    case IV_KEY_LEFT:
        return "LEFT";
    case IV_KEY_RIGHT:
        return "RIGHT";
    default:
        return "OTHER";
    }
}

static int inside(int x, int y, int rx, int ry, int rw, int rh)
{
    return x >= rx && x < rx + rw && y >= ry && y < ry + rh;
}

static void handle_touch(int x, int y)
{
    if (inside(x, y, 10, ACTION_Y, 200, ACTION_H)) {
        settings_save();
        CloseApp();
        return;
    }
    if (inside(x, y, 230, ACTION_Y, 240, ACTION_H)) {
        full_refresh();
        return;
    }
    if (inside(x, y, 490, ACTION_Y, ScreenWidth() - 500, ACTION_H)) {
        run_network_now();
        draw_network_area();
        cfg.partial_refreshes++;
        draw_refresh_counts(DISPLAY_Y + 36);
        PartialUpdate(0, NET_Y, ScreenWidth(), NET_H);
        return;
    }

    touch_x = x;
    touch_y = y;
    cfg.taps++;
    snprintf(cfg.last_touch, sizeof(cfg.last_touch), "(%d,%d)", x, y);
    draw_input_area();
    partial_refresh_input();
    settings_save();
}

static int main_handler(int type, int par1, int par2)
{
    switch (type) {
    case EVT_INIT:
        /* Fullscreen application: do not reserve the InkView status panel.
         * Without this, later full refreshes move the framebuffer down by
         * PanelHeight() (70 pixels on PB629). */
        SetPanelType(PANEL_DISABLED);
        font_big = OpenFont(DEFAULTFONTB, 24, 1);
        font_body = OpenFont(DEFAULTFONT, 18, 1);
        font_small = OpenFont(DEFAULTFONT, 14, 1);
        settings_load();
        cfg.runs++;
        settings_save();
        break;

    case EVT_SHOW:
        cfg.full_refreshes++;
        draw_all();
        FullUpdate();
        return 1;

    case EVT_POINTERUP:
        handle_touch(par1, par2);
        return 1;

    case EVT_KEYDOWN:
        copy_text(cfg.last_key, sizeof(cfg.last_key), key_name(par1));
        cfg.keys++;
        settings_save();
        draw_input_area();
        full_refresh();
        return 1;

    case EVT_EXIT:
        settings_save();
        if (font_big)
            CloseFont(font_big);
        if (font_body)
            CloseFont(font_body);
        if (font_small)
            CloseFont(font_small);
        break;
    }
    return 0;
}

int main(int argc, char **argv)
{
    (void)argc;
    (void)argv;
    curl_global_init(CURL_GLOBAL_DEFAULT);
    mkdir(APP_DIR, 0777);
    InkViewMain(main_handler);
    return 0;
}
