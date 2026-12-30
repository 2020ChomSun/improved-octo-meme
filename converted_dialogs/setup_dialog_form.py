"""Converted Tkinter UI for LibreOffice dialog ``SetupDialogForm``."""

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


class SetupDialogFormDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/SetupDialogForm.xml``."""

    DIALOG_NAME = 'SetupDialogForm'
    WINDOW_ID = 'dlgSetupDialogForm'
    WINDOW_TITLE = 'Setup Dialog Form'
    DEFAULT_WIDTH = 360
    DEFAULT_HEIGHT = 241
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # text: lblDialogTitle
        self.lblDialogTitle_var = tk.StringVar(value='System Setup Console')
        self.vars['lblDialogTitle'] = self.lblDialogTitle_var
        self.lblDialogTitle = tk.Label(
            self.window,
            textvariable=self.lblDialogTitle_var,
            bg='#1b365d',
            fg='#ffffff',
            font=make_font('Liberation Sans', 16, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.lblDialogTitle.place(x=scale_x(80), y=scale_y(10), width=scale_x(200), height=scale_y(18))
        self.controls['lblDialogTitle'] = self.lblDialogTitle
        # button: btnRunSetup
        self.btnRunSetup = tk.Button(
            self.window,
            text='Run Full System Setup',
            bg='#2a6099',
            fg='#ffffff',
            activebackground='#2a6099',
            activeforeground='#ffffff',
            highlightbackground='#2a6099',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnRunSetup', m='vnd.sun.star.script:Standard.modFullSetupWizard.RunFullSetupSequence?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnRunSetup.place(x=scale_x(20), y=scale_y(72), width=scale_x(105), height=scale_y(20))
        self.controls['btnRunSetup'] = self.btnRunSetup
        # button: btnVerifySystem
        self.btnVerifySystem = tk.Button(
            self.window,
            text='Verify System Setup',
            bg='#5eb91e',
            fg='#ffffff',
            activebackground='#5eb91e',
            activeforeground='#ffffff',
            highlightbackground='#5eb91e',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnVerifySystem', m='vnd.sun.star.script:Standard.modSystemSetup.btnVerifySystem_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnVerifySystem.place(x=scale_x(235), y=scale_y(72), width=scale_x(105), height=scale_y(20))
        self.controls['btnVerifySystem'] = self.btnVerifySystem
        # button: btnImportExternal
        self.btnImportExternal = tk.Button(
            self.window,
            text='Import External Data',
            bg='#8e44ad',
            fg='#ffffff',
            activebackground='#8e44ad',
            activeforeground='#ffffff',
            highlightbackground='#8e44ad',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnImportExternal', m='vnd.sun.star.script:Standard.modExternalDataImport.btnImportExtData_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnImportExternal.place(x=scale_x(20), y=scale_y(122), width=scale_x(105), height=scale_y(20))
        self.controls['btnImportExternal'] = self.btnImportExternal
        # button: brnImportCaD
        self.brnImportCaD = tk.Button(
            self.window,
            text='Import CAD Data',
            bg='#8e44ad',
            fg='#ffffff',
            activebackground='#8e44ad',
            activeforeground='#ffffff',
            highlightbackground='#8e44ad',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='brnImportCaD', m='vnd.sun.star.script:Standard.modCADImport.ImportCADSearchData?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.brnImportCaD.place(x=scale_x(127), y=scale_y(72), width=scale_x(105), height=scale_y(20))
        self.controls['brnImportCaD'] = self.brnImportCaD
        # button: btnImportReturnAddr
        self.btnImportReturnAddr = tk.Button(
            self.window,
            text='Import Return Addr',
            bg='#8e44ad',
            fg='#ffffff',
            activebackground='#8e44ad',
            activeforeground='#ffffff',
            highlightbackground='#8e44ad',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnImportReturnAddr', m='vnd.sun.star.script:Standard.modReturnAddressImport.ImportReturnAddressData?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnImportReturnAddr.place(x=scale_x(127), y=scale_y(97), width=scale_x(105), height=scale_y(20))
        self.controls['btnImportReturnAddr'] = self.btnImportReturnAddr
        # button: btnCloseSetup
        self.btnCloseSetup = tk.Button(
            self.window,
            text='Close Setup Console',
            bg='#5eb91e',
            fg='#ffffff',
            activebackground='#5eb91e',
            activeforeground='#ffffff',
            highlightbackground='#5eb91e',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnCloseSetup', m='vnd.sun.star.script:Standard.modSystemSetup.btnCloseSetup_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnCloseSetup.place(x=scale_x(235), y=scale_y(121), width=scale_x(105), height=scale_y(20))
        self.controls['btnCloseSetup'] = self.btnCloseSetup
        # text: lblStatusMsg
        self.lblStatusMsg_var = tk.StringVar(value='Ready...')
        self.vars['lblStatusMsg'] = self.lblStatusMsg_var
        self.lblStatusMsg = tk.Label(
            self.window,
            textvariable=self.lblStatusMsg_var,
            bg='#ffffd7',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='sunken',
            wraplength=max(1, scale_x(310) - 8),
        )
        self.lblStatusMsg.place(x=scale_x(25), y=scale_y(176), width=scale_x(310), height=scale_y(25))
        self.controls['lblStatusMsg'] = self.lblStatusMsg
        # progressmeter: pbSetupProgress
        self.pbSetupProgress_var = tk.IntVar(value=1)
        self.vars['pbSetupProgress'] = self.pbSetupProgress_var
        self.pbSetupProgress = ttk.Progressbar(
            self.window,
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.pbSetupProgress_var,
        )
        self.pbSetupProgress.place(x=scale_x(24), y=scale_y(208), width=scale_x(310), height=scale_y(15))
        self.controls['pbSetupProgress'] = self.pbSetupProgress
        # Hidden zero-sized control from XML: 'ProgressBar1' (progressmeter, 0x2)
        self.ProgressBar1 = None
        # Hidden zero-sized control from XML: 'ProgressBar2' (progressmeter, 2x0)
        self.ProgressBar2 = None
        # Hidden zero-sized control from XML: 'ProgressBar3' (progressmeter, 2x0)
        self.ProgressBar3 = None
        # titledbox: grpStatusFrame
        self.grpStatusFrame = tk.LabelFrame(
            self.window,
            text='System Status & Progress',
            bg='#ffff00',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self._group_boxes.append(self.grpStatusFrame)
        self.grpStatusFrame.place(x=scale_x(15), y=scale_y(161), width=scale_x(330), height=scale_y(70))
        self.controls['grpStatusFrame'] = self.grpStatusFrame
        # titledbox: grpSetupSysOps
        self.grpSetupSysOps = tk.LabelFrame(
            self.window,
            text='Setup System Operations',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Regular'),
        )
        self._group_boxes.append(self.grpSetupSysOps)
        self.grpSetupSysOps.place(x=scale_x(15), y=scale_y(55), width=scale_x(330), height=scale_y(100))
        self.controls['grpSetupSysOps'] = self.grpSetupSysOps
        # button: btnExportCSV
        self.btnExportCSV = tk.Button(
            self.window,
            text='Export New CSV',
            bg='#8e44ad',
            fg='#ffffff',
            activebackground='#8e44ad',
            activeforeground='#ffffff',
            highlightbackground='#8e44ad',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnExportCSV', m='vnd.sun.star.script:Standard.modExportCSV.ExportAndMergeCSVData?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnExportCSV.place(x=scale_x(127), y=scale_y(122), width=scale_x(105), height=scale_y(20))
        self.controls['btnExportCSV'] = self.btnExportCSV
        # button: btnSystemSetupHelp
        self.btnSystemSetupHelp = tk.Button(
            self.window,
            text='Setup Console Help',
            bg='#000000',
            fg='#ffffff',
            activebackground='#000000',
            activeforeground='#ffffff',
            highlightbackground='#000000',
            font=make_font('Liberation Sans', 12, 'Bold'),
            command=lambda cid='btnSystemSetupHelp', m='vnd.sun.star.script:Standard.modMailingListBtns.btnSetupConsoleHelp_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnSystemSetupHelp.place(x=scale_x(266), y=scale_y(44), width=scale_x(80), height=scale_y(12))
        self.controls['btnSystemSetupHelp'] = self.btnSystemSetupHelp
        # button: btnSystemPreviewTabs
        self.btnSystemPreviewTabs = tk.Button(
            self.window,
            text='System Preview Tabs',
            bg='#ff860d',
            fg='#ffffff',
            activebackground='#ff860d',
            activeforeground='#ffffff',
            highlightbackground='#ff860d',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnSystemPreviewTabs', m='vnd.sun.star.script:Standard.modMailingListBtns.btnSystemPreviewTabs_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnSystemPreviewTabs.place(x=scale_x(20), y=scale_y(97), width=scale_x(105), height=scale_y(20))
        self.controls['btnSystemPreviewTabs'] = self.btnSystemPreviewTabs
        # img: imgBlueWhiteLeft
        _photo_imgBlueWhiteLeft = load_scaled_photo('imgBlueWhiteLeft', scale_x(40), scale_y(35), None)
        if _photo_imgBlueWhiteLeft is not None:
            self._images.append(_photo_imgBlueWhiteLeft)
        self.imgBlueWhiteLeft = tk.Label(
            self.window,
            image=_photo_imgBlueWhiteLeft if _photo_imgBlueWhiteLeft is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgBlueWhiteLeft.place(x=scale_x(5), y=scale_y(1), width=scale_x(40), height=scale_y(35))
        self.controls['imgBlueWhiteLeft'] = self.imgBlueWhiteLeft
        # img: imgBlueWhiteRight
        _photo_imgBlueWhiteRight = load_scaled_photo('imgBlueWhiteRight', scale_x(40), scale_y(35), None)
        if _photo_imgBlueWhiteRight is not None:
            self._images.append(_photo_imgBlueWhiteRight)
        self.imgBlueWhiteRight = tk.Label(
            self.window,
            image=_photo_imgBlueWhiteRight if _photo_imgBlueWhiteRight is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgBlueWhiteRight.place(x=scale_x(314), y=scale_y(1), width=scale_x(40), height=scale_y(35))
        self.controls['imgBlueWhiteRight'] = self.imgBlueWhiteRight
        # button: btnDisaterRecovery
        self.btnDisaterRecovery = tk.Button(
            self.window,
            text='Disaster Recovery',
            bg='#ff4000',
            fg='#ffffff',
            activebackground='#ff4000',
            activeforeground='#ffffff',
            highlightbackground='#ff4000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnDisaterRecovery', m='vnd.sun.star.script:Standard.modSystemSetup.btnExternalDisasterBackup_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnDisaterRecovery.place(x=scale_x(235), y=scale_y(97), width=scale_x(105), height=scale_y(20))
        self.controls['btnDisaterRecovery'] = self.btnDisaterRecovery


def main() -> None:
    app = SetupDialogFormDialog()
    app.run()


if __name__ == '__main__':
    main()
