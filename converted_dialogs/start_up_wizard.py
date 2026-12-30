"""Converted Tkinter UI for LibreOffice dialog ``StartUpWizard``."""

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


class StartUpWizardDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/StartUpWizard.xml``."""

    DIALOG_NAME = 'StartUpWizard'
    WINDOW_ID = 'StartUpWizard'
    WINDOW_TITLE = 'Start Up Wizard'
    DEFAULT_WIDTH = 333
    DEFAULT_HEIGHT = 152
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # text: lblStartUpWizard
        self.lblStartUpWizard_var = tk.StringVar(value='Start Up Wizard Console')
        self.vars['lblStartUpWizard'] = self.lblStartUpWizard_var
        self.lblStartUpWizard = tk.Label(
            self.window,
            textvariable=self.lblStartUpWizard_var,
            bg='#000000',
            fg='#ffffff',
            font=make_font('Liberation Sans', 15, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.lblStartUpWizard.place(x=scale_x(60), y=scale_y(5), width=scale_x(214), height=scale_y(15))
        self.controls['lblStartUpWizard'] = self.lblStartUpWizard
        # titledbox: grpSetupWizardProcessing
        self.grpSetupWizardProcessing = tk.LabelFrame(
            self.window,
            text='Setup Wizard Processing',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 15, 'Bold'),
        )
        self._group_boxes.append(self.grpSetupWizardProcessing)
        self.grpSetupWizardProcessing.place(x=scale_x(24), y=scale_y(48), width=scale_x(280), height=scale_y(76))
        self.controls['grpSetupWizardProcessing'] = self.grpSetupWizardProcessing
        # img: imgBuildingConstructionRight
        _photo_imgBuildingConstructionRight = load_scaled_photo('imgBuildingConstructionRight', scale_x(46), scale_y(42), None)
        if _photo_imgBuildingConstructionRight is not None:
            self._images.append(_photo_imgBuildingConstructionRight)
        self.imgBuildingConstructionRight = tk.Label(
            self.window,
            image=_photo_imgBuildingConstructionRight if _photo_imgBuildingConstructionRight is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgBuildingConstructionRight.place(x=scale_x(280), y=scale_y(3), width=scale_x(46), height=scale_y(42))
        self.controls['imgBuildingConstructionRight'] = self.imgBuildingConstructionRight
        # progressmeter: pbStartUpWizard
        self.pbStartUpWizard_var = tk.IntVar(value=0)
        self.vars['pbStartUpWizard'] = self.pbStartUpWizard_var
        self.pbStartUpWizard = ttk.Progressbar(
            self.window,
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.pbStartUpWizard_var,
        )
        self.pbStartUpWizard.place(x=scale_x(29), y=scale_y(99), width=scale_x(270), height=scale_y(15))
        self.controls['pbStartUpWizard'] = self.pbStartUpWizard
        # text: lblStartUpWizardMsg
        self.lblStartUpWizardMsg_var = tk.StringVar(value='')
        self.vars['lblStartUpWizardMsg'] = self.lblStartUpWizardMsg_var
        self.lblStartUpWizardMsg = tk.Label(
            self.window,
            textvariable=self.lblStartUpWizardMsg_var,
            bg='#ffff00',
            fg='#000000',
            font=make_font(None, None, None),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblStartUpWizardMsg.place(x=scale_x(29), y=scale_y(71), width=scale_x(270), height=scale_y(15))
        self.controls['lblStartUpWizardMsg'] = self.lblStartUpWizardMsg
        # img: imgBuildingConstructionLeft
        _photo_imgBuildingConstructionLeft = load_scaled_photo('imgBuildingConstructionLeft', scale_x(46), scale_y(42), None)
        if _photo_imgBuildingConstructionLeft is not None:
            self._images.append(_photo_imgBuildingConstructionLeft)
        self.imgBuildingConstructionLeft = tk.Label(
            self.window,
            image=_photo_imgBuildingConstructionLeft if _photo_imgBuildingConstructionLeft is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgBuildingConstructionLeft.place(x=scale_x(5), y=scale_y(3), width=scale_x(46), height=scale_y(42))
        self.controls['imgBuildingConstructionLeft'] = self.imgBuildingConstructionLeft


def main() -> None:
    app = StartUpWizardDialog()
    app.run()


if __name__ == '__main__':
    main()
