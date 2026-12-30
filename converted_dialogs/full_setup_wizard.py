"""Converted Tkinter UI for LibreOffice dialog ``FullSetupWizard``."""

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


class FullSetupWizardDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/FullSetupWizard.xml``."""

    DIALOG_NAME = 'FullSetupWizard'
    WINDOW_ID = 'FullSetupWizard'
    WINDOW_TITLE = 'Run Full System Setup'
    DEFAULT_WIDTH = 333
    DEFAULT_HEIGHT = 153
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # titledbox: grpRunFullSetup
        self.grpRunFullSetup = tk.LabelFrame(
            self.window,
            text='Run Full Setup',
            bg='#ffff00',
            fg='#000000',
            font=make_font('Liberation Sans', 15, 'Bold'),
        )
        self._group_boxes.append(self.grpRunFullSetup)
        self.grpRunFullSetup.place(x=scale_x(27), y=scale_y(49), width=scale_x(280), height=scale_y(76))
        self.controls['grpRunFullSetup'] = self.grpRunFullSetup
        # text: lblRunFullSetup
        self.lblRunFullSetup_var = tk.StringVar(value='')
        self.vars['lblRunFullSetup'] = self.lblRunFullSetup_var
        self.lblRunFullSetup = tk.Label(
            self.window,
            textvariable=self.lblRunFullSetup_var,
            bg='#ffff00',
            fg='#000000',
            font=make_font(None, None, None),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblRunFullSetup.place(x=scale_x(31), y=scale_y(72), width=scale_x(270), height=scale_y(15))
        self.controls['lblRunFullSetup'] = self.lblRunFullSetup
        # progressmeter: pbRunFullSetup
        self.pbRunFullSetup_var = tk.IntVar(value=0)
        self.vars['pbRunFullSetup'] = self.pbRunFullSetup_var
        self.pbRunFullSetup = ttk.Progressbar(
            self.window,
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.pbRunFullSetup_var,
        )
        self.pbRunFullSetup.place(x=scale_x(31), y=scale_y(100), width=scale_x(270), height=scale_y(15))
        self.controls['pbRunFullSetup'] = self.pbRunFullSetup
        # text: lblFullSetupConsole
        self.lblFullSetupConsole_var = tk.StringVar(value='Run Full Setup Console')
        self.vars['lblFullSetupConsole'] = self.lblFullSetupConsole_var
        self.lblFullSetupConsole = tk.Label(
            self.window,
            textvariable=self.lblFullSetupConsole_var,
            bg='#000000',
            fg='#ffffff',
            font=make_font('Liberation Sans', 15, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.lblFullSetupConsole.place(x=scale_x(60), y=scale_y(4), width=scale_x(214), height=scale_y(15))
        self.controls['lblFullSetupConsole'] = self.lblFullSetupConsole
        # img: imgMailingEnvelopeLeft
        _photo_imgMailingEnvelopeLeft = load_scaled_photo('imgMailingEnvelopeLeft', scale_x(47), scale_y(40), None)
        if _photo_imgMailingEnvelopeLeft is not None:
            self._images.append(_photo_imgMailingEnvelopeLeft)
        self.imgMailingEnvelopeLeft = tk.Label(
            self.window,
            image=_photo_imgMailingEnvelopeLeft if _photo_imgMailingEnvelopeLeft is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgMailingEnvelopeLeft.place(x=scale_x(1), y=scale_y(3), width=scale_x(47), height=scale_y(40))
        self.controls['imgMailingEnvelopeLeft'] = self.imgMailingEnvelopeLeft
        # img: imgMailingEnvelopeRight
        _photo_imgMailingEnvelopeRight = load_scaled_photo('imgMailingEnvelopeRight', scale_x(47), scale_y(40), None)
        if _photo_imgMailingEnvelopeRight is not None:
            self._images.append(_photo_imgMailingEnvelopeRight)
        self.imgMailingEnvelopeRight = tk.Label(
            self.window,
            image=_photo_imgMailingEnvelopeRight if _photo_imgMailingEnvelopeRight is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgMailingEnvelopeRight.place(x=scale_x(284), y=scale_y(1), width=scale_x(47), height=scale_y(40))
        self.controls['imgMailingEnvelopeRight'] = self.imgMailingEnvelopeRight


def main() -> None:
    app = FullSetupWizardDialog()
    app.run()


if __name__ == '__main__':
    main()
