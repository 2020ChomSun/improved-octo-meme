"""Converted Tkinter UI for LibreOffice dialog ``ShutdownDialogForm``."""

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


class ShutdownDialogFormDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/ShutdownDialogForm.xml``."""

    DIALOG_NAME = 'ShutdownDialogForm'
    WINDOW_ID = 'dlgShutdownDialogForm'
    WINDOW_TITLE = 'Shutdown Dialog Form'
    DEFAULT_WIDTH = 360
    DEFAULT_HEIGHT = 262
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # text: SystemShutdown
        self.SystemShutdown_var = tk.StringVar(value='System Shutdown Console')
        self.vars['SystemShutdown'] = self.SystemShutdown_var
        self.SystemShutdown = tk.Label(
            self.window,
            textvariable=self.SystemShutdown_var,
            bg='#000000',
            fg='#ffffff',
            font=make_font('Liberation Sans', 16, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.SystemShutdown.place(x=scale_x(92), y=scale_y(5), width=scale_x(176), height=scale_y(15))
        self.controls['SystemShutdown'] = self.SystemShutdown
        # titledbox: grpSave
        self.grpSave = tk.LabelFrame(
            self.window,
            text='Save & Close Controls',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
        )
        self._group_boxes.append(self.grpSave)
        self.grpSave.place(x=scale_x(15), y=scale_y(34), width=scale_x(331), height=scale_y(48))
        self.controls['grpSave'] = self.grpSave
        # textfield: txtmsgSaveClose
        self.txtmsgSaveClose_var = tk.StringVar(value='"Do you want to save changes before closing?"')
        self.vars['txtmsgSaveClose'] = self.txtmsgSaveClose_var
        self.txtmsgSaveClose = tk.Entry(
            self.window,
            textvariable=self.txtmsgSaveClose_var,
            bg='#dee6ef',
            fg='#000000',
            readonlybackground='#dee6ef',
            font=make_font('Liberation Sans', 15, 'Bold'),
            justify='left',
            bd=0,
            highlightthickness=0,
        )
        self.txtmsgSaveClose.place(x=scale_x(22), y=scale_y(45), width=scale_x(316), height=scale_y(13))
        self.controls['txtmsgSaveClose'] = self.txtmsgSaveClose
        # button: btnSave
        self.btnSave = tk.Button(
            self.window,
            text='Save Document',
            bg='#127622',
            fg='#ffffff',
            activebackground='#127622',
            activeforeground='#ffffff',
            highlightbackground='#127622',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnSave', m='vnd.sun.star.script:Standard.modShutDownEngine.btnSave_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnSave.place(x=scale_x(26), y=scale_y(60), width=scale_x(90), height=scale_y(17))
        self.controls['btnSave'] = self.btnSave
        # button: btnDontSave
        self.btnDontSave = tk.Button(
            self.window,
            text="Don't Save Document",
            bg='#c9211e',
            fg='#ffffff',
            activebackground='#c9211e',
            activeforeground='#ffffff',
            highlightbackground='#c9211e',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnDontSave', m='vnd.sun.star.script:Standard.modShutDownEngine.btnDontSave_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnDontSave.place(x=scale_x(129), y=scale_y(60), width=scale_x(90), height=scale_y(17))
        self.controls['btnDontSave'] = self.btnDontSave
        # titledbox: grpTabReview&Editing
        self.grpTabReview_Editing = tk.LabelFrame(
            self.window,
            text='Tab Review & Editing',
            bg='#ffff00',
            fg='#000000',
            font=make_font('Liberation Sans', 16, 'Bold'),
        )
        self._group_boxes.append(self.grpTabReview_Editing)
        self.grpTabReview_Editing.place(x=scale_x(15), y=scale_y(85), width=scale_x(334), height=scale_y(48))
        self.controls['grpTabReview&Editing'] = self.grpTabReview_Editing
        # textfield: txtmReviewEdit
        self.txtmReviewEdit_var = tk.StringVar(value='"Navigate directly to sheet tabs to review or make corrections."')
        self.vars['txtmReviewEdit'] = self.txtmReviewEdit_var
        self.txtmReviewEdit = tk.Entry(
            self.window,
            textvariable=self.txtmReviewEdit_var,
            bg='#dee6ef',
            fg='#000000',
            readonlybackground='#dee6ef',
            font=make_font('Liberation Sans', 15, 'Bold'),
            justify='left',
            bd=0,
            highlightthickness=0,
        )
        self.txtmReviewEdit.place(x=scale_x(22), y=scale_y(97), width=scale_x(316), height=scale_y(13))
        self.controls['txtmReviewEdit'] = self.txtmReviewEdit
        # button: btnGoMailingList
        self.btnGoMailingList = tk.Button(
            self.window,
            text='Open Mailing List Tab',
            bg='#ffd428',
            fg='#000000',
            activebackground='#ffd428',
            activeforeground='#000000',
            highlightbackground='#ffd428',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnGoMailingList', m='vnd.sun.star.script:Standard.modShutDownEngine.btnGoMailingList_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnGoMailingList.place(x=scale_x(24), y=scale_y(113), width=scale_x(90), height=scale_y(17))
        self.controls['btnGoMailingList'] = self.btnGoMailingList
        # button: btnGoReturnAddress
        self.btnGoReturnAddress = tk.Button(
            self.window,
            text='Open Return Address Tab',
            bg='#ffd428',
            fg='#000000',
            activebackground='#ffd428',
            activeforeground='#000000',
            highlightbackground='#ffd428',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnGoReturnAddress', m='vnd.sun.star.script:Standard.modShutDownEngine.btnGoReturnAddress_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnGoReturnAddress.place(x=scale_x(234), y=scale_y(113), width=scale_x(103), height=scale_y(17))
        self.controls['btnGoReturnAddress'] = self.btnGoReturnAddress
        # titledbox: grpApplicationTermination
        self.grpApplicationTermination = tk.LabelFrame(
            self.window,
            text='Application Termination',
            bg='#ffff00',
            fg='#000000',
            font=make_font('Liberation Sans', 16, 'Bold'),
        )
        self._group_boxes.append(self.grpApplicationTermination)
        self.grpApplicationTermination.place(x=scale_x(15), y=scale_y(137), width=scale_x(334), height=scale_y(48))
        self.controls['grpApplicationTermination'] = self.grpApplicationTermination
        # textfield: txtmsgApplicationTermination
        self.txtmsgApplicationTermination_var = tk.StringVar(value='"Select Cancel to return to the form, or Exit to shutdown LibreOffice."')
        self.vars['txtmsgApplicationTermination'] = self.txtmsgApplicationTermination_var
        self.txtmsgApplicationTermination = tk.Entry(
            self.window,
            textvariable=self.txtmsgApplicationTermination_var,
            bg='#dee6ef',
            fg='#000000',
            readonlybackground='#dee6ef',
            font=make_font('Liberation Sans', 15, 'Bold'),
            justify='left',
            bd=0,
            highlightthickness=0,
        )
        self.txtmsgApplicationTermination.place(x=scale_x(20), y=scale_y(152), width=scale_x(316), height=scale_y(13))
        self.controls['txtmsgApplicationTermination'] = self.txtmsgApplicationTermination
        # titledbox: grpSystemProgress&Feedback
        self.grpSystemProgress_Feedback = tk.LabelFrame(
            self.window,
            text='System Progress & Feeback',
            bg='#ffff00',
            fg='#000000',
            font=make_font('Liberation Sans', 16, 'Bold'),
        )
        self._group_boxes.append(self.grpSystemProgress_Feedback)
        self.grpSystemProgress_Feedback.place(x=scale_x(15), y=scale_y(193), width=scale_x(334), height=scale_y(62))
        self.controls['grpSystemProgress&Feedback'] = self.grpSystemProgress_Feedback
        # button: btnCancel_Click
        self.btnCancel_Click = tk.Button(
            self.window,
            text='Cancel',
            bg='#000000',
            fg='#ffffff',
            activebackground='#000000',
            activeforeground='#ffffff',
            highlightbackground='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnCancel_Click', m='vnd.sun.star.script:Standard.modShutDownEngine.btnCancel_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnCancel_Click.place(x=scale_x(24), y=scale_y(165), width=scale_x(90), height=scale_y(17))
        self.controls['btnCancel_Click'] = self.btnCancel_Click
        # button: btnReturn_Click
        self.btnReturn_Click = tk.Button(
            self.window,
            text='Return',
            bg='#ff8000',
            fg='#ffffff',
            activebackground='#ff8000',
            activeforeground='#ffffff',
            highlightbackground='#ff8000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnReturn_Click', m='vnd.sun.star.script:Standard.modShutDownEngine.btnReturn_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnReturn_Click.place(x=scale_x(247), y=scale_y(60), width=scale_x(90), height=scale_y(17))
        self.controls['btnReturn_Click'] = self.btnReturn_Click
        # img: imgExitLeft
        _photo_imgExitLeft = load_scaled_photo('imgExitLeft', scale_x(53), scale_y(24), None)
        if _photo_imgExitLeft is not None:
            self._images.append(_photo_imgExitLeft)
        self.imgExitLeft = tk.Label(
            self.window,
            image=_photo_imgExitLeft if _photo_imgExitLeft is not None else '',
            bg='#ffffff',
            bd=0,
        )
        self.imgExitLeft.place(x=scale_x(15), y=scale_y(7), width=scale_x(53), height=scale_y(24))
        self.controls['imgExitLeft'] = self.imgExitLeft
        # Hidden zero-sized control from XML: 'ImageControl1' (img, 0x2)
        self.ImageControl1 = None
        # Hidden zero-sized control from XML: 'ImageControl2' (img, 2x0)
        self.ImageControl2 = None
        # text: lblStatusMsgShutdown
        self.lblStatusMsgShutdown_var = tk.StringVar(value='Ready................')
        self.vars['lblStatusMsgShutdown'] = self.lblStatusMsgShutdown_var
        self.lblStatusMsgShutdown = tk.Label(
            self.window,
            textvariable=self.lblStatusMsgShutdown_var,
            bg='#f6f9d4',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='sunken',
            wraplength=max(1, scale_x(318) - 8),
        )
        self.lblStatusMsgShutdown.place(x=scale_x(22), y=scale_y(207), width=scale_x(318), height=scale_y(23))
        self.controls['lblStatusMsgShutdown'] = self.lblStatusMsgShutdown
        # button: btnExit_Exit
        self.btnExit_Exit = tk.Button(
            self.window,
            text='Exit',
            bg='#ff4000',
            fg='#ffffff',
            activebackground='#ff4000',
            activeforeground='#ffffff',
            highlightbackground='#ff4000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnExit_Exit', m='vnd.sun.star.script:Standard.modShutDownEngine.btnExit_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnExit_Exit.place(x=scale_x(246), y=scale_y(165), width=scale_x(90), height=scale_y(17))
        self.controls['btnExit_Exit'] = self.btnExit_Exit
        # progressmeter: pbShutdownProgress
        self.pbShutdownProgress_var = tk.IntVar(value=0)
        self.vars['pbShutdownProgress'] = self.pbShutdownProgress_var
        self.pbShutdownProgress = ttk.Progressbar(
            self.window,
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.pbShutdownProgress_var,
        )
        self.pbShutdownProgress.place(x=scale_x(22), y=scale_y(234), width=scale_x(318), height=scale_y(15))
        self.controls['pbShutdownProgress'] = self.pbShutdownProgress
        # img: imgExitRight
        _photo_imgExitRight = load_scaled_photo('imgExitRight', scale_x(54), scale_y(25), 'Pictures/10000001000000D900000058AEC44F81.png')
        if _photo_imgExitRight is not None:
            self._images.append(_photo_imgExitRight)
        self.imgExitRight = tk.Label(
            self.window,
            image=_photo_imgExitRight if _photo_imgExitRight is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgExitRight.place(x=scale_x(291), y=scale_y(5), width=scale_x(54), height=scale_y(25))
        self.controls['imgExitRight'] = self.imgExitRight
        # button: btnBackupReportsShutdown
        self.btnBackupReportsShutdown = tk.Button(
            self.window,
            text='Backup Reports',
            bg='#2a6099',
            fg='#ffffff',
            activebackground='#2a6099',
            activeforeground='#ffffff',
            highlightbackground='#2a6099',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnBackupReportsShutdown', m='vnd.sun.star.script:Standard.modShutDownEngine.btnDontSave_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnBackupReportsShutdown.place(x=scale_x(130), y=scale_y(113), width=scale_x(90), height=scale_y(17))
        self.controls['btnBackupReportsShutdown'] = self.btnBackupReportsShutdown


def main() -> None:
    app = ShutdownDialogFormDialog()
    app.run()


if __name__ == '__main__':
    main()
