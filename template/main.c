/* Minimal PocketBook Verse (PB629) InkView application template. */
#include <stdio.h>
#include "inkview.h"

static ifont *font;

static void draw(void)
{
    ClearScreen();
    SetFont(font, BLACK);
    DrawTextRect(0, 0, ScreenWidth(), ScreenHeight(),
                 "Hello from my PB629 app!\n\nTap or press a key to exit.",
                 ALIGN_CENTER | VALIGN_MIDDLE);
    FullUpdate();
}

static int handler(int type, int par1, int par2)
{
    (void)par1;
    (void)par2;
    switch (type) {
    case EVT_INIT:
        /* Use the whole panel. Without this, InkView reserves a 70-pixel
         * status panel on PB629 and later full refreshes are offset. */
        SetPanelType(PANEL_DISABLED);
        font = OpenFont(DEFAULTFONT, 28, 1);
        break;
    case EVT_SHOW:
        draw();
        break;
    case EVT_POINTERUP:
    case EVT_KEYDOWN:
        CloseApp();
        return 1;
    case EVT_EXIT:
        if (font)
            CloseFont(font);
        break;
    }
    return 0;
}

int main(void)
{
    InkViewMain(handler);
    return 0;
}
