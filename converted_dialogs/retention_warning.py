"""Converted Tkinter UI for LibreOffice dialog ``RetentionWarning``."""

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


class RetentionWarningDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/RetentionWarning.xml``."""

    DIALOG_NAME = 'RetentionWarning'
    WINDOW_ID = 'dlgRetentionWarning'
    WINDOW_TITLE = 'Retention Vault Warning System'
    DEFAULT_WIDTH = 292
    DEFAULT_HEIGHT = 167
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # Hidden zero-sized control from XML: 'ImageControl3' (img, 0x2)
        self.ImageControl3 = None
        # text: lblRetentionWarning
        self.lblRetentionWarning_var = tk.StringVar(value='Retention Vault Warning Console')
        self.vars['lblRetentionWarning'] = self.lblRetentionWarning_var
        self.lblRetentionWarning = tk.Label(
            self.window,
            textvariable=self.lblRetentionWarning_var,
            bg='#ffde59',
            fg='#000000',
            font=make_font('Liberation Sans', 16, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.lblRetentionWarning.place(x=scale_x(62), y=scale_y(7), width=scale_x(164), height=scale_y(13))
        self.controls['lblRetentionWarning'] = self.lblRetentionWarning
        # text: lblWarningMessage
        self.lblWarningMessage_var = tk.StringVar(value=' ')
        self.vars['lblWarningMessage'] = self.lblWarningMessage_var
        self.lblWarningMessage = tk.Label(
            self.window,
            textvariable=self.lblWarningMessage_var,
            bg='#ffeb3b',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
            wraplength=max(1, scale_x(244) - 8),
        )
        self.lblWarningMessage.place(x=scale_x(25), y=scale_y(64), width=scale_x(244), height=scale_y(15))
        self.controls['lblWarningMessage'] = self.lblWarningMessage
        # button: btnRestore
        self.btnRestore = tk.Button(
            self.window,
            text='Restore Record(s)',
            bg='#127622',
            fg='#ffffff',
            activebackground='#127622',
            activeforeground='#ffffff',
            highlightbackground='#127622',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnRestore', m='vnd.sun.star.script:Standard.modRetentionWarning.btnRestore_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnRestore.place(x=scale_x(13), y=scale_y(140), width=scale_x(79), height=scale_y(19))
        self.controls['btnRestore'] = self.btnRestore
        # button: btnPurge
        self.btnPurge = tk.Button(
            self.window,
            text='Purge Expired Record(s)',
            bg='#4b2204',
            fg='#ffffff',
            activebackground='#4b2204',
            activeforeground='#ffffff',
            highlightbackground='#4b2204',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPurge', m='vnd.sun.star.script:Standard.modRetentionWarning.btnPurge_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPurge.place(x=scale_x(95), y=scale_y(140), width=scale_x(100), height=scale_y(19))
        self.controls['btnPurge'] = self.btnPurge
        # button: btnCloseWarning
        self.btnCloseWarning = tk.Button(
            self.window,
            text='Close Warning',
            bg='#e6e905',
            fg='#000000',
            activebackground='#e6e905',
            activeforeground='#000000',
            highlightbackground='#e6e905',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnCloseWarning', m='vnd.sun.star.script:Standard.modRetentionWarning.btnCloseWarning_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnCloseWarning.place(x=scale_x(200), y=scale_y(140), width=scale_x(79), height=scale_y(19))
        self.controls['btnCloseWarning'] = self.btnCloseWarning
        # text: lblExplanation
        self.lblExplanation_var = tk.StringVar(value='')
        self.vars['lblExplanation'] = self.lblExplanation_var
        self.lblExplanation = tk.Label(
            self.window,
            textvariable=self.lblExplanation_var,
            bg='#ffffe0',
            fg='#000000',
            font=make_font('Liberation Sans', 11, 'Bold'),
            anchor='nw',
            justify='left',
            bd=1,
            relief='sunken',
            wraplength=max(1, scale_x(266) - 8),
        )
        self.lblExplanation.place(x=scale_x(13), y=scale_y(85), width=scale_x(266), height=scale_y(50))
        self.controls['lblExplanation'] = self.lblExplanation
        # img: imgSymbolAlertLeft
        _photo_imgSymbolAlertLeft = load_scaled_photo('imgSymbolAlertLeft', scale_x(54), scale_y(48), None)
        if _photo_imgSymbolAlertLeft is not None:
            self._images.append(_photo_imgSymbolAlertLeft)
        self.imgSymbolAlertLeft = tk.Label(
            self.window,
            image=_photo_imgSymbolAlertLeft if _photo_imgSymbolAlertLeft is not None else '',
            bg='#dc3545',
            bd=0,
        )
        self.imgSymbolAlertLeft.place(x=scale_x(3), y=scale_y(4), width=scale_x(54), height=scale_y(48))
        self.controls['imgSymbolAlertLeft'] = self.imgSymbolAlertLeft
        # progressmeter: pbRetentionProgress
        self.pbRetentionProgress_var = tk.IntVar(value=0)
        self.vars['pbRetentionProgress'] = self.pbRetentionProgress_var
        self.pbRetentionProgress = ttk.Progressbar(
            self.window,
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.pbRetentionProgress_var,
        )
        self.pbRetentionProgress.place(x=scale_x(62), y=scale_y(32), width=scale_x(164), height=scale_y(15))
        self.controls['pbRetentionProgress'] = self.pbRetentionProgress
        # img: imgSymbolAlertRight
        _photo_imgSymbolAlertRight = load_scaled_photo('imgSymbolAlertRight', scale_x(54), scale_y(51), None)
        if _photo_imgSymbolAlertRight is not None:
            self._images.append(_photo_imgSymbolAlertRight)
        self.imgSymbolAlertRight = tk.Label(
            self.window,
            image=_photo_imgSymbolAlertRight if _photo_imgSymbolAlertRight is not None else '',
            bg='#dc3545',
            bd=0,
        )
        self.imgSymbolAlertRight.place(x=scale_x(234), y=scale_y(4), width=scale_x(54), height=scale_y(51))
        self.controls['imgSymbolAlertRight'] = self.imgSymbolAlertRight


def main() -> None:
    app = RetentionWarningDialog()
    app.run()


if __name__ == '__main__':
    main()
