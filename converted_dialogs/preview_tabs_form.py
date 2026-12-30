"""Converted Tkinter UI for LibreOffice dialog ``PreviewTabsForm``."""

from __future__ import annotations

from pathlib import Path
import sys
import tkinter as tk
from tkinter import ttk

if __package__ in (None, ''):
    _pkg_parent = str(Path(__file__).resolve().parent.parent)
    if _pkg_parent not in sys.path:
        sys.path.insert(0, _pkg_parent)
    from converted_dialogs.dialog_runtime import (
        BaseConvertedDialog,
        load_scaled_photo,
        make_font,
        scale_x,
        scale_y,
    )
else:
    from .dialog_runtime import (
        BaseConvertedDialog,
        load_scaled_photo,
        make_font,
        scale_x,
        scale_y,
    )


class PreviewTabsFormDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/PreviewTabsForm.xml``."""

    DIALOG_NAME = 'PreviewTabsForm'
    WINDOW_ID = 'PreviewTabsForm'
    WINDOW_TITLE = 'Preview Tabs Form'
    DEFAULT_WIDTH = 333
    DEFAULT_HEIGHT = 154
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # text: lblSysPreviewNav
        self.lblSysPreviewNav_var = tk.StringVar(value='System Preview Console')
        self.vars['lblSysPreviewNav'] = self.lblSysPreviewNav_var
        self.lblSysPreviewNav = tk.Label(
            self.window,
            textvariable=self.lblSysPreviewNav_var,
            bg='#000000',
            fg='#ffffff',
            font=make_font('Liberation Sans', 16, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.lblSysPreviewNav.place(x=scale_x(69), y=scale_y(3), width=scale_x(195), height=scale_y(15))
        self.controls['lblSysPreviewNav'] = self.lblSysPreviewNav
        # button: btnMailingList
        self.btnMailingList = tk.Button(
            self.window,
            text='Preview Mailing List',
            bg='#00a933',
            fg='#ffffff',
            activebackground='#00a933',
            activeforeground='#ffffff',
            highlightbackground='#00a933',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnMailingList', m='vnd.sun.star.script:Standard.modPreviewConsole.btnTabPreviewMailingList_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnMailingList.place(x=scale_x(18), y=scale_y(48), width=scale_x(95), height=scale_y(15))
        self.controls['btnMailingList'] = self.btnMailingList
        # titledbox: grpSysPreviewNav
        self.grpSysPreviewNav = tk.LabelFrame(
            self.window,
            text='Previews',
            bg='#ffff00',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
        )
        self._group_boxes.append(self.grpSysPreviewNav)
        self.grpSysPreviewNav.place(x=scale_x(7), y=scale_y(31), width=scale_x(316), height=scale_y(110))
        self.controls['grpSysPreviewNav'] = self.grpSysPreviewNav
        # button: btnReturnAddr
        self.btnReturnAddr = tk.Button(
            self.window,
            text='Preview Return Addr',
            bg='#00a933',
            fg='#ffffff',
            activebackground='#00a933',
            activeforeground='#ffffff',
            highlightbackground='#00a933',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnReturnAddr', m='vnd.sun.star.script:Standard.modPreviewConsole.btnTabPreviewReturnAddr_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnReturnAddr.place(x=scale_x(18), y=scale_y(69), width=scale_x(95), height=scale_y(15))
        self.controls['btnReturnAddr'] = self.btnReturnAddr
        # button: btnStatusLog
        self.btnStatusLog = tk.Button(
            self.window,
            text='Preview Status Log',
            bg='#00a933',
            fg='#ffffff',
            activebackground='#00a933',
            activeforeground='#ffffff',
            highlightbackground='#00a933',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnStatusLog', m='vnd.sun.star.script:Standard.modPreviewConsole.btnTabPreviewStatusLog_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnStatusLog.place(x=scale_x(115), y=scale_y(48), width=scale_x(95), height=scale_y(15))
        self.controls['btnStatusLog'] = self.btnStatusLog
        # button: btnHelp
        self.btnHelp = tk.Button(
            self.window,
            text='Help',
            bg='#00a933',
            fg='#ffffff',
            activebackground='#00a933',
            activeforeground='#ffffff',
            highlightbackground='#00a933',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnHelp', m='vnd.sun.star.script:Standard.modPreviewConsole.btnHelp_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnHelp.place(x=scale_x(213), y=scale_y(69), width=scale_x(95), height=scale_y(15))
        self.controls['btnHelp'] = self.btnHelp
        # progressmeter: pbPreviewNav
        self.pbPreviewNav_var = tk.IntVar(value=0)
        self.vars['pbPreviewNav'] = self.pbPreviewNav_var
        self.pbPreviewNav = ttk.Progressbar(
            self.window,
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.pbPreviewNav_var,
        )
        self.pbPreviewNav.place(x=scale_x(17), y=scale_y(115), width=scale_x(300), height=scale_y(15))
        self.controls['pbPreviewNav'] = self.pbPreviewNav
        # text: lblPreviewNavMsg
        self.lblPreviewNavMsg_var = tk.StringVar(value='Ready........................')
        self.vars['lblPreviewNavMsg'] = self.lblPreviewNavMsg_var
        self.lblPreviewNavMsg = tk.Label(
            self.window,
            textvariable=self.lblPreviewNavMsg_var,
            bg='#d4ea6b',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblPreviewNavMsg.place(x=scale_x(17), y=scale_y(90), width=scale_x(300), height=scale_y(15))
        self.controls['lblPreviewNavMsg'] = self.lblPreviewNavMsg
        # Hidden zero-sized control from XML: 'ImageControl2' (img, 2x0)
        self.ImageControl2 = None
        # button: btnPreviewDelRecords
        self.btnPreviewDelRecords = tk.Button(
            self.window,
            text='Preview DEL Records',
            bg='#00a933',
            fg='#ffffff',
            activebackground='#00a933',
            activeforeground='#ffffff',
            highlightbackground='#00a933',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnPreviewDelRecords', m='vnd.sun.star.script:Standard.modPreviewConsole.btnTabPreviewDELRecords_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPreviewDelRecords.place(x=scale_x(115), y=scale_y(69), width=scale_x(95), height=scale_y(15))
        self.controls['btnPreviewDelRecords'] = self.btnPreviewDelRecords
        # button: btnReturnToSetup
        self.btnReturnToSetup = tk.Button(
            self.window,
            text='Rtn Setup Console',
            bg='#00a933',
            fg='#ffffff',
            activebackground='#00a933',
            activeforeground='#ffffff',
            highlightbackground='#00a933',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnReturnToSetup', m='vnd.sun.star.script:Standard.modPreviewConsole.btnReturnToSetupFromTabs_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnReturnToSetup.place(x=scale_x(214), y=scale_y(48), width=scale_x(95), height=scale_y(15))
        self.controls['btnReturnToSetup'] = self.btnReturnToSetup
        # img: imgGmailStartUpLeft
        _photo_imgGmailStartUpLeft = load_scaled_photo('imgGmailStartUpLeft', scale_x(33), scale_y(25), None)
        if _photo_imgGmailStartUpLeft is not None:
            self._images.append(_photo_imgGmailStartUpLeft)
        self.imgGmailStartUpLeft = tk.Label(
            self.window,
            image=_photo_imgGmailStartUpLeft if _photo_imgGmailStartUpLeft is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgGmailStartUpLeft.place(x=scale_x(1), y=scale_y(3), width=scale_x(33), height=scale_y(25))
        self.controls['imgGmailStartUpLeft'] = self.imgGmailStartUpLeft
        # img: imgGmailStartUpRight
        _photo_imgGmailStartUpRight = load_scaled_photo('imgGmailStartUpRight', scale_x(33), scale_y(25), None)
        if _photo_imgGmailStartUpRight is not None:
            self._images.append(_photo_imgGmailStartUpRight)
        self.imgGmailStartUpRight = tk.Label(
            self.window,
            image=_photo_imgGmailStartUpRight if _photo_imgGmailStartUpRight is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgGmailStartUpRight.place(x=scale_x(298), y=scale_y(1), width=scale_x(33), height=scale_y(25))
        self.controls['imgGmailStartUpRight'] = self.imgGmailStartUpRight


def main() -> None:
    app = PreviewTabsFormDialog()
    app.run()


if __name__ == '__main__':
    main()
