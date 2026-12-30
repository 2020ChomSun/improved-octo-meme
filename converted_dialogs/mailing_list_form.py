"""Converted Tkinter UI for LibreOffice dialog ``MailingListForm``."""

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


class MailingListFormDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/MailingListForm.xml``."""

    DIALOG_NAME = 'MailingListForm'
    WINDOW_ID = 'dlgMailingListForm'
    WINDOW_TITLE = 'Mailing List Form'
    DEFAULT_WIDTH = 620
    DEFAULT_HEIGHT = 369
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # button: btnSave_Click
        self.btnSave_Click = tk.Button(
            self.window,
            text='Save Record',
            bg='#069a2e',
            fg='#ffffff',
            activebackground='#069a2e',
            activeforeground='#ffffff',
            highlightbackground='#069a2e',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnSave_Click', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnSaveRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnSave_Click.place(x=scale_x(116), y=scale_y(92), width=scale_x(85), height=scale_y(15))
        self.controls['btnSave_Click'] = self.btnSave_Click
        # button: btnClose_Click
        self.btnClose_Click = tk.Button(
            self.window,
            text='Close',
            bg='#000000',
            fg='#ffffff',
            activebackground='#000000',
            activeforeground='#ffffff',
            highlightbackground='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnClose_Click', m='vnd.sun.star.script:Standard.modNavigationController.btnMailingClose_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnClose_Click.place(x=scale_x(502), y=scale_y(111), width=scale_x(85), height=scale_y(15))
        self.controls['btnClose_Click'] = self.btnClose_Click
        # Hidden zero-sized control from XML: 'ListBox2' (menulist, 2x0)
        self.ListBox2 = None
        # Hidden zero-sized control from XML: 'HeaderLogo' (text, 0x2)
        self.HeaderLogo = None
        # Hidden zero-sized control from XML: 'TextField1' (textfield, 0x2)
        self.TextField1 = None
        # button: btnPrevious_Click
        self.btnPrevious_Click = tk.Button(
            self.window,
            text='Previous Record',
            bg='#ff5429',
            fg='#ffffff',
            activebackground='#ff5429',
            activeforeground='#ffffff',
            highlightbackground='#ff5429',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPrevious_Click', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnPreviousRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPrevious_Click.place(x=scale_x(25), y=scale_y(73), width=scale_x(85), height=scale_y(15))
        self.controls['btnPrevious_Click'] = self.btnPrevious_Click
        # button: btnNext_Click
        self.btnNext_Click = tk.Button(
            self.window,
            text='Next Record',
            bg='#04aa6c',
            fg='#ffffff',
            activebackground='#04aa6c',
            activeforeground='#ffffff',
            highlightbackground='#04aa6c',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnNext_Click', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnNextRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnNext_Click.place(x=scale_x(25), y=scale_y(92), width=scale_x(85), height=scale_y(15))
        self.controls['btnNext_Click'] = self.btnNext_Click
        # button: btnSearch_Click
        self.btnSearch_Click = tk.Button(
            self.window,
            text='Search Records',
            bg='#ff972f',
            fg='#000000',
            activebackground='#ff972f',
            activeforeground='#000000',
            highlightbackground='#ff972f',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnSearch_Click', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnSearchRecords_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnSearch_Click.place(x=scale_x(25), y=scale_y(54), width=scale_x(85), height=scale_y(15))
        self.controls['btnSearch_Click'] = self.btnSearch_Click
        # button: btnUpdate_Click
        self.btnUpdate_Click = tk.Button(
            self.window,
            text='Update Record',
            bg='#729fcf',
            fg='#ffffff',
            activebackground='#729fcf',
            activeforeground='#ffffff',
            highlightbackground='#729fcf',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnUpdate_Click', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnUpdateRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnUpdate_Click.place(x=scale_x(25), y=scale_y(111), width=scale_x(85), height=scale_y(15))
        self.controls['btnUpdate_Click'] = self.btnUpdate_Click
        # button: btnDelete_Click
        self.btnDelete_Click = tk.Button(
            self.window,
            text='Delete Record',
            bg='#ff7b59',
            fg='#ffffff',
            activebackground='#ff7b59',
            activeforeground='#ffffff',
            highlightbackground='#ff7b59',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnDelete_Click', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnDeleteRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnDelete_Click.place(x=scale_x(116), y=scale_y(54), width=scale_x(85), height=scale_y(15))
        self.controls['btnDelete_Click'] = self.btnDelete_Click
        # numericfield: numRecordCount
        self.numRecordCount_var = tk.StringVar(value='0')
        self.vars['numRecordCount'] = self.numRecordCount_var
        self.numRecordCount = tk.Entry(
            self.window,
            textvariable=self.numRecordCount_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='center',
            bd=1,
            state='readonly',
        )
        self.numRecordCount.place(x=scale_x(93), y=scale_y(320), width=scale_x(74), height=scale_y(12))
        self.controls['numRecordCount'] = self.numRecordCount
        # Hidden zero-sized control from XML: 'CommandButton1' (button, 2x0)
        self.CommandButton1 = None
        # button: btnPrintLabels
        self.btnPrintLabels = tk.Button(
            self.window,
            text='Print Labels',
            bg='#0052cc',
            fg='#ffffff',
            activebackground='#0052cc',
            activeforeground='#ffffff',
            highlightbackground='#0052cc',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPrintLabels', m='vnd.sun.star.script:Standard.modPrintLabels.btnPrintLabels_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPrintLabels.place(x=scale_x(244), y=scale_y(54), width=scale_x(85), height=scale_y(15))
        self.controls['btnPrintLabels'] = self.btnPrintLabels
        # button: btnPrintLetters_Click
        self.btnPrintLetters_Click = tk.Button(
            self.window,
            text='Print Letters',
            bg='#ea7500',
            fg='#ffffff',
            activebackground='#ea7500',
            activeforeground='#ffffff',
            highlightbackground='#ea7500',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPrintLetters_Click', m='vnd.sun.star.script:Standard.modPrintLetters.btnPrintLetters_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPrintLetters_Click.place(x=scale_x(244), y=scale_y(73), width=scale_x(85), height=scale_y(15))
        self.controls['btnPrintLetters_Click'] = self.btnPrintLetters_Click
        # button: btnPrintLtrLbl_Click
        self.btnPrintLtrLbl_Click = tk.Button(
            self.window,
            text='Print Single Ltr/Lbl',
            bg='#bbe33d',
            fg='#000000',
            activebackground='#bbe33d',
            activeforeground='#000000',
            highlightbackground='#bbe33d',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPrintLtrLbl_Click', m='vnd.sun.star.script:Standard.modPrintLtrLblBtn.btnPrintSingleLtrLbl_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPrintLtrLbl_Click.place(x=scale_x(243), y=scale_y(92), width=scale_x(85), height=scale_y(15))
        self.controls['btnPrintLtrLbl_Click'] = self.btnPrintLtrLbl_Click
        # button: btnOpenSetup
        self.btnOpenSetup = tk.Button(
            self.window,
            text='Open Setup',
            bg='#666666',
            fg='#ffffff',
            activebackground='#666666',
            activeforeground='#ffffff',
            highlightbackground='#666666',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnOpenSetup', m='vnd.sun.star.script:Standard.modShowMailingListForm.OpenSetup?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnOpenSetup.place(x=scale_x(502), y=scale_y(73), width=scale_x(85), height=scale_y(15))
        self.controls['btnOpenSetup'] = self.btnOpenSetup
        # button: btnPrintReport
        self.btnPrintReport = tk.Button(
            self.window,
            text='Print Report',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPrintReport', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnPrintReport_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPrintReport.place(x=scale_x(373), y=scale_y(73), width=scale_x(85), height=scale_y(15))
        self.controls['btnPrintReport'] = self.btnPrintReport
        # text: lblConsoleTitle
        self.lblConsoleTitle_var = tk.StringVar(value='Mailing List Console')
        self.vars['lblConsoleTitle'] = self.lblConsoleTitle_var
        self.lblConsoleTitle = tk.Label(
            self.window,
            textvariable=self.lblConsoleTitle_var,
            bg='#1b365d',
            fg='#ffffff',
            font=make_font('Liberation Sans', 16, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.lblConsoleTitle.place(x=scale_x(133), y=scale_y(1), width=scale_x(355), height=scale_y(18))
        self.controls['lblConsoleTitle'] = self.lblConsoleTitle
        # button: btnUndeleteRecord
        self.btnUndeleteRecord = tk.Button(
            self.window,
            text='Undelete Record',
            bg='#7b3d00',
            fg='#ffffff',
            activebackground='#7b3d00',
            activeforeground='#ffffff',
            highlightbackground='#7b3d00',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnUndeleteRecord', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnUndeleteRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnUndeleteRecord.place(x=scale_x(116), y=scale_y(73), width=scale_x(85), height=scale_y(15))
        self.controls['btnUndeleteRecord'] = self.btnUndeleteRecord
        # text: lblTotalRecords
        self.lblTotalRecords_var = tk.StringVar(value='Total Records')
        self.vars['lblTotalRecords'] = self.lblTotalRecords_var
        self.lblTotalRecords = tk.Label(
            self.window,
            textvariable=self.lblTotalRecords_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.lblTotalRecords.place(x=scale_x(27), y=scale_y(320), width=scale_x(58), height=scale_y(13))
        self.controls['lblTotalRecords'] = self.lblTotalRecords
        # titledbox: grpMaiingListActions
        self.grpMaiingListActions = tk.LabelFrame(
            self.window,
            text='Mailing List Actions',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
        )
        self._group_boxes.append(self.grpMaiingListActions)
        self.grpMaiingListActions.place(x=scale_x(20), y=scale_y(37), width=scale_x(186), height=scale_y(100))
        self.controls['grpMaiingListActions'] = self.grpMaiingListActions
        # titledbox: grpPrintActions
        self.grpPrintActions = tk.LabelFrame(
            self.window,
            text='Print Actions',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
        )
        self._group_boxes.append(self.grpPrintActions)
        self.grpPrintActions.place(x=scale_x(233), y=scale_y(37), width=scale_x(105), height=scale_y(100))
        self.controls['grpPrintActions'] = self.grpPrintActions
        # textfield: txtLanguageOverrideCode
        self.txtLanguageOverrideCode_var = tk.StringVar(value='')
        self.vars['txtLanguageOverrideCode'] = self.txtLanguageOverrideCode_var
        self.txtLanguageOverrideCode = tk.Entry(
            self.window,
            textvariable=self.txtLanguageOverrideCode_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtLanguageOverrideCode.place(x=scale_x(204), y=scale_y(299), width=scale_x(50), height=scale_y(13))
        self.controls['txtLanguageOverrideCode'] = self.txtLanguageOverrideCode
        # text: lblHomeVisitDate
        self.lblHomeVisitDate_var = tk.StringVar(value='Home Visit Date')
        self.vars['lblHomeVisitDate'] = self.lblHomeVisitDate_var
        self.lblHomeVisitDate = tk.Label(
            self.window,
            textvariable=self.lblHomeVisitDate_var,
            bg='#dee7e5',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblHomeVisitDate.place(x=scale_x(263), y=scale_y(160), width=scale_x(60), height=scale_y(12))
        self.controls['lblHomeVisitDate'] = self.lblHomeVisitDate
        # textfield: txtRecordUpdate
        self.txtRecordUpdate_var = tk.StringVar(value='')
        self.vars['txtRecordUpdate'] = self.txtRecordUpdate_var
        self.txtRecordUpdate = tk.Entry(
            self.window,
            textvariable=self.txtRecordUpdate_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtRecordUpdate.place(x=scale_x(329), y=scale_y(178), width=scale_x(100), height=scale_y(12))
        self.controls['txtRecordUpdate'] = self.txtRecordUpdate
        # text: lblRecordsUpdate
        self.lblRecordsUpdate_var = tk.StringVar(value='Records Update')
        self.vars['lblRecordsUpdate'] = self.lblRecordsUpdate_var
        self.lblRecordsUpdate = tk.Label(
            self.window,
            textvariable=self.lblRecordsUpdate_var,
            bg='#dee7e5',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblRecordsUpdate.place(x=scale_x(263), y=scale_y(180), width=scale_x(60), height=scale_y(12))
        self.controls['lblRecordsUpdate'] = self.lblRecordsUpdate
        # text: lblAtHome
        self.lblAtHome_var = tk.StringVar(value='At Home')
        self.vars['lblAtHome'] = self.lblAtHome_var
        self.lblAtHome = tk.Label(
            self.window,
            textvariable=self.lblAtHome_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblAtHome.place(x=scale_x(263), y=scale_y(200), width=scale_x(33), height=scale_y(12))
        self.controls['lblAtHome'] = self.lblAtHome
        # Hidden zero-sized control from XML: 'TextField4' (textfield, 2x0)
        self.TextField4 = None
        # Hidden zero-sized control from XML: 'TextField5' (textfield, 2x0)
        self.TextField5 = None
        # Hidden zero-sized control from XML: 'ListBox1' (menulist, 2x0)
        self.ListBox1 = None
        # titledbox: grpSystemActions
        self.grpSystemActions = tk.LabelFrame(
            self.window,
            text='System Actions',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
        )
        self._group_boxes.append(self.grpSystemActions)
        self.grpSystemActions.place(x=scale_x(492), y=scale_y(37), width=scale_x(105), height=scale_y(100))
        self.controls['grpSystemActions'] = self.grpSystemActions
        # titledbox: grpMailingListInputs
        self.grpMailingListInputs = tk.LabelFrame(
            self.window,
            text='Mailing List Inputs',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
        )
        self._group_boxes.append(self.grpMailingListInputs)
        self.grpMailingListInputs.place(x=scale_x(20), y=scale_y(141), width=scale_x(426), height=scale_y(219))
        self.controls['grpMailingListInputs'] = self.grpMailingListInputs
        # menulist: lstAtHome
        self.lstAtHome_var = tk.StringVar()
        self.vars['lstAtHome'] = self.lstAtHome_var
        self.lstAtHome = ttk.Combobox(
            self.window,
            textvariable=self.lstAtHome_var,
            values=['YES', 'NO', 'UNKNOWN', 'UNRESPONSIVE'],
            state='readonly',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self.lstAtHome.place(x=scale_x(329), y=scale_y(198), width=scale_x(100), height=scale_y(12))
        self.controls['lstAtHome'] = self.lstAtHome
        # menulist: lstDoNotCall
        self.lstDoNotCall_var = tk.StringVar()
        self.vars['lstDoNotCall'] = self.lstDoNotCall_var
        self.lstDoNotCall = ttk.Combobox(
            self.window,
            textvariable=self.lstDoNotCall_var,
            values=['YES', 'NO', 'UNRESPONSIVE'],
            state='readonly',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self.lstDoNotCall.place(x=scale_x(329), y=scale_y(218), width=scale_x(100), height=scale_y(12))
        self.controls['lstDoNotCall'] = self.lstDoNotCall
        # menulist: lstNotAtHome
        self.lstNotAtHome_var = tk.StringVar()
        self.vars['lstNotAtHome'] = self.lstNotAtHome_var
        self.lstNotAtHome = ttk.Combobox(
            self.window,
            textvariable=self.lstNotAtHome_var,
            values=['YES', 'NO'],
            state='readonly',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self.lstNotAtHome.place(x=scale_x(329), y=scale_y(238), width=scale_x(100), height=scale_y(12))
        self.controls['lstNotAtHome'] = self.lstNotAtHome
        # menulist: lstNonEnglish
        self.lstNonEnglish_var = tk.StringVar()
        self.vars['lstNonEnglish'] = self.lstNonEnglish_var
        self.lstNonEnglish = ttk.Combobox(
            self.window,
            textvariable=self.lstNonEnglish_var,
            values=['YES', 'NO', 'UNRESPONSIVE'],
            state='readonly',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self.lstNonEnglish.place(x=scale_x(329), y=scale_y(258), width=scale_x(100), height=scale_y(12))
        self.controls['lstNonEnglish'] = self.lstNonEnglish
        # menulist: lstLetters
        self.lstLetters_var = tk.StringVar()
        self.vars['lstLetters'] = self.lstLetters_var
        self.lstLetters = ttk.Combobox(
            self.window,
            textvariable=self.lstLetters_var,
            values=['YES', 'NO', 'UNRESPONSIVE'],
            state='readonly',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self.lstLetters.place(x=scale_x(329), y=scale_y(278), width=scale_x(100), height=scale_y(12))
        self.controls['lstLetters'] = self.lstLetters
        # img: imgCautionSign
        _photo_imgCautionSign = load_scaled_photo('imgCautionSign', scale_x(21), scale_y(21), None)
        if _photo_imgCautionSign is not None:
            self._images.append(_photo_imgCautionSign)
        self.imgCautionSign = tk.Label(
            self.window,
            image=_photo_imgCautionSign if _photo_imgCautionSign is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgCautionSign.place(x=scale_x(174), y=scale_y(314), width=scale_x(21), height=scale_y(21))
        self.controls['imgCautionSign'] = self.imgCautionSign
        # button: btnMailingListPreview
        self.btnMailingListPreview = tk.Button(
            self.window,
            text='Mailing List Preview',
            bg='#0052cc',
            fg='#ffffff',
            activebackground='#0052cc',
            activeforeground='#ffffff',
            highlightbackground='#0052cc',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnMailingListPreview', m='vnd.sun.star.script:Standard.modMailingListNav.btnMailingListPreview_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnMailingListPreview.place(x=scale_x(465), y=scale_y(156), width=scale_x(120), height=scale_y(15))
        self.controls['btnMailingListPreview'] = self.btnMailingListPreview
        # titledbox: grpMailingListActions
        self.grpMailingListActions = tk.LabelFrame(
            self.window,
            text='Preview & Action Controls',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
        )
        self._group_boxes.append(self.grpMailingListActions)
        self.grpMailingListActions.place(x=scale_x(458), y=scale_y(141), width=scale_x(140), height=scale_y(219))
        self.controls['grpMailingListActions'] = self.grpMailingListActions
        # button: btnReturnAddressPreview
        self.btnReturnAddressPreview = tk.Button(
            self.window,
            text='Return Address Preview',
            bg='#0052cc',
            fg='#ffffff',
            activebackground='#0052cc',
            activeforeground='#ffffff',
            highlightbackground='#0052cc',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnReturnAddressPreview', m='vnd.sun.star.script:Standard.modMailingListNav.btnReturnAddressPreview_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnReturnAddressPreview.place(x=scale_x(465), y=scale_y(175), width=scale_x(120), height=scale_y(15))
        self.controls['btnReturnAddressPreview'] = self.btnReturnAddressPreview
        # text: lblDoNotCall
        self.lblDoNotCall_var = tk.StringVar(value='Do Not Call')
        self.vars['lblDoNotCall'] = self.lblDoNotCall_var
        self.lblDoNotCall = tk.Label(
            self.window,
            textvariable=self.lblDoNotCall_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblDoNotCall.place(x=scale_x(263), y=scale_y(220), width=scale_x(45), height=scale_y(12))
        self.controls['lblDoNotCall'] = self.lblDoNotCall
        # text: lblNotAtHome
        self.lblNotAtHome_var = tk.StringVar(value='Not At Home')
        self.vars['lblNotAtHome'] = self.lblNotAtHome_var
        self.lblNotAtHome = tk.Label(
            self.window,
            textvariable=self.lblNotAtHome_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblNotAtHome.place(x=scale_x(263), y=scale_y(240), width=scale_x(48), height=scale_y(12))
        self.controls['lblNotAtHome'] = self.lblNotAtHome
        # text: lblNonEnglish
        self.lblNonEnglish_var = tk.StringVar(value='Non English')
        self.vars['lblNonEnglish'] = self.lblNonEnglish_var
        self.lblNonEnglish = tk.Label(
            self.window,
            textvariable=self.lblNonEnglish_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblNonEnglish.place(x=scale_x(263), y=scale_y(260), width=scale_x(46), height=scale_y(12))
        self.controls['lblNonEnglish'] = self.lblNonEnglish
        # text: lblLetters
        self.lblLetters_var = tk.StringVar(value='Letters')
        self.vars['lblLetters'] = self.lblLetters_var
        self.lblLetters = tk.Label(
            self.window,
            textvariable=self.lblLetters_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblLetters.place(x=scale_x(263), y=scale_y(280), width=scale_x(27), height=scale_y(12))
        self.controls['lblLetters'] = self.lblLetters
        # textfield: lblGender
        self.lblGender_var = tk.StringVar(value='Gender')
        self.vars['lblGender'] = self.lblGender_var
        self.lblGender = tk.Label(
            self.window,
            textvariable=self.lblGender_var,
            bg='#dee7e5',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=0,
            relief='flat',
        )
        self.lblGender.place(x=scale_x(263), y=scale_y(300), width=scale_x(28), height=scale_y(12))
        self.controls['lblGender'] = self.lblGender
        # text: lblRemarks
        self.lblRemarks_var = tk.StringVar(value='Remarks')
        self.vars['lblRemarks'] = self.lblRemarks_var
        self.lblRemarks = tk.Label(
            self.window,
            textvariable=self.lblRemarks_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblRemarks.place(x=scale_x(263), y=scale_y(320), width=scale_x(35), height=scale_y(12))
        self.controls['lblRemarks'] = self.lblRemarks
        # textfield: lblLanguageCode
        self.lblLanguageCode_var = tk.StringVar(value='Language Code')
        self.vars['lblLanguageCode'] = self.lblLanguageCode_var
        self.lblLanguageCode = tk.Label(
            self.window,
            textvariable=self.lblLanguageCode_var,
            bg='#dee7e5',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblLanguageCode.place(x=scale_x(29), y=scale_y(300), width=scale_x(60), height=scale_y(13))
        self.controls['lblLanguageCode'] = self.lblLanguageCode
        # text: lblZipcode
        self.lblZipcode_var = tk.StringVar(value='Zipcode')
        self.vars['lblZipcode'] = self.lblZipcode_var
        self.lblZipcode = tk.Label(
            self.window,
            textvariable=self.lblZipcode_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblZipcode.place(x=scale_x(29), y=scale_y(279), width=scale_x(32), height=scale_y(12))
        self.controls['lblZipcode'] = self.lblZipcode
        # text: lblState
        self.lblState_var = tk.StringVar(value='State')
        self.vars['lblState'] = self.lblState_var
        self.lblState = tk.Label(
            self.window,
            textvariable=self.lblState_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblState.place(x=scale_x(29), y=scale_y(259), width=scale_x(22), height=scale_y(12))
        self.controls['lblState'] = self.lblState
        # text: lblCityName
        self.lblCityName_var = tk.StringVar(value='City Name')
        self.vars['lblCityName'] = self.lblCityName_var
        self.lblCityName = tk.Label(
            self.window,
            textvariable=self.lblCityName_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblCityName.place(x=scale_x(28), y=scale_y(238), width=scale_x(39), height=scale_y(15))
        self.controls['lblCityName'] = self.lblCityName
        # text: lblStreetName
        self.lblStreetName_var = tk.StringVar(value='Street Name')
        self.vars['lblStreetName'] = self.lblStreetName_var
        self.lblStreetName = tk.Label(
            self.window,
            textvariable=self.lblStreetName_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblStreetName.place(x=scale_x(29), y=scale_y(219), width=scale_x(47), height=scale_y(12))
        self.controls['lblStreetName'] = self.lblStreetName
        # textfield: lblName
        self.lblName_var = tk.StringVar(value='Name')
        self.vars['lblName'] = self.lblName_var
        self.lblName = tk.Label(
            self.window,
            textvariable=self.lblName_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblName.place(x=scale_x(29), y=scale_y(180), width=scale_x(25), height=scale_y(12))
        self.controls['lblName'] = self.lblName
        # text: lblType
        self.lblType_var = tk.StringVar(value='Type')
        self.vars['lblType'] = self.lblType_var
        self.lblType = tk.Label(
            self.window,
            textvariable=self.lblType_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblType.place(x=scale_x(29), y=scale_y(160), width=scale_x(20), height=scale_y(12))
        self.controls['lblType'] = self.lblType
        # text: lblStreetNumber
        self.lblStreetNumber_var = tk.StringVar(value='Street Number')
        self.vars['lblStreetNumber'] = self.lblStreetNumber_var
        self.lblStreetNumber = tk.Label(
            self.window,
            textvariable=self.lblStreetNumber_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblStreetNumber.place(x=scale_x(29), y=scale_y(200), width=scale_x(58), height=scale_y(12))
        self.controls['lblStreetNumber'] = self.lblStreetNumber
        # text: lblLanguageOverrideCode
        self.lblLanguageOverrideCode_var = tk.StringVar(value='Override Code')
        self.vars['lblLanguageOverrideCode'] = self.lblLanguageOverrideCode_var
        self.lblLanguageOverrideCode = tk.Label(
            self.window,
            textvariable=self.lblLanguageOverrideCode_var,
            bg='#dee7e5',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblLanguageOverrideCode.place(x=scale_x(146), y=scale_y(302), width=scale_x(58), height=scale_y(13))
        self.controls['lblLanguageOverrideCode'] = self.lblLanguageOverrideCode
        # textfield: txtHomeVisitDate
        self.txtHomeVisitDate_var = tk.StringVar(value='')
        self.vars['txtHomeVisitDate'] = self.txtHomeVisitDate_var
        self.txtHomeVisitDate = tk.Entry(
            self.window,
            textvariable=self.txtHomeVisitDate_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtHomeVisitDate.place(x=scale_x(329), y=scale_y(158), width=scale_x(100), height=scale_y(12))
        self.controls['txtHomeVisitDate'] = self.txtHomeVisitDate
        # textfield: txtStreetNumber
        self.txtStreetNumber_var = tk.StringVar(value='')
        self.vars['txtStreetNumber'] = self.txtStreetNumber_var
        self.txtStreetNumber = tk.Entry(
            self.window,
            textvariable=self.txtStreetNumber_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
        )
        self.txtStreetNumber.place(x=scale_x(93), y=scale_y(200), width=scale_x(160), height=scale_y(12))
        self.controls['txtStreetNumber'] = self.txtStreetNumber
        # textfield: txtStreetName
        self.txtStreetName_var = tk.StringVar(value='')
        self.vars['txtStreetName'] = self.txtStreetName_var
        self.txtStreetName = tk.Entry(
            self.window,
            textvariable=self.txtStreetName_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
        )
        self.txtStreetName.place(x=scale_x(93), y=scale_y(218), width=scale_x(160), height=scale_y(12))
        self.controls['txtStreetName'] = self.txtStreetName
        # textfield: txtType
        self.txtType_var = tk.StringVar(value='')
        self.vars['txtType'] = self.txtType_var
        self.txtType = tk.Entry(
            self.window,
            textvariable=self.txtType_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
        )
        self.txtType.place(x=scale_x(93), y=scale_y(160), width=scale_x(160), height=scale_y(12))
        self.controls['txtType'] = self.txtType
        # textfield: txtName
        self.txtName_var = tk.StringVar(value='')
        self.vars['txtName'] = self.txtName_var
        self.txtName = tk.Entry(
            self.window,
            textvariable=self.txtName_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
        )
        self.txtName.place(x=scale_x(93), y=scale_y(180), width=scale_x(160), height=scale_y(12))
        self.controls['txtName'] = self.txtName
        # textfield: txtCityName
        self.txtCityName_var = tk.StringVar(value='')
        self.vars['txtCityName'] = self.txtCityName_var
        self.txtCityName = tk.Entry(
            self.window,
            textvariable=self.txtCityName_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
        )
        self.txtCityName.place(x=scale_x(93), y=scale_y(238), width=scale_x(160), height=scale_y(12))
        self.controls['txtCityName'] = self.txtCityName
        # textfield: txtState
        self.txtState_var = tk.StringVar(value='')
        self.vars['txtState'] = self.txtState_var
        self.txtState = tk.Entry(
            self.window,
            textvariable=self.txtState_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
        )
        self.txtState.place(x=scale_x(93), y=scale_y(258), width=scale_x(160), height=scale_y(12))
        self.controls['txtState'] = self.txtState
        # textfield: txtZipcode
        self.txtZipcode_var = tk.StringVar(value='')
        self.vars['txtZipcode'] = self.txtZipcode_var
        self.txtZipcode = tk.Entry(
            self.window,
            textvariable=self.txtZipcode_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
        )
        self.txtZipcode.place(x=scale_x(93), y=scale_y(278), width=scale_x(160), height=scale_y(12))
        self.controls['txtZipcode'] = self.txtZipcode
        # textfield: txtLanguageCode
        self.txtLanguageCode_var = tk.StringVar(value='')
        self.vars['txtLanguageCode'] = self.txtLanguageCode_var
        self.txtLanguageCode = tk.Entry(
            self.window,
            textvariable=self.txtLanguageCode_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtLanguageCode.place(x=scale_x(93), y=scale_y(300), width=scale_x(50), height=scale_y(13))
        self.controls['txtLanguageCode'] = self.txtLanguageCode
        # textfield: txtRemarks
        self.txtRemarks = tk.Text(
            self.window,
            bg='#ffffff',
            fg='#000000',
            font=make_font('Liberation Sans', None, 'Bold'),
            bd=1,
            wrap='word',
        )
        self.txtRemarks.place(x=scale_x(329), y=scale_y(317), width=scale_x(100), height=scale_y(30))
        self.controls['txtRemarks'] = self.txtRemarks
        # titledbox: grpSystemMaitenance
        self.grpSystemMaitenance = tk.LabelFrame(
            self.window,
            text='System Maintenance',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
        )
        self._group_boxes.append(self.grpSystemMaitenance)
        self.grpSystemMaitenance.place(x=scale_x(365), y=scale_y(38), width=scale_x(105), height=scale_y(100))
        self.controls['grpSystemMaitenance'] = self.grpSystemMaitenance
        # button: CommandButton2
        self.CommandButton2 = tk.Button(
            self.window,
            text='Records Report',
            bg='#2880b9',
            fg='#ffffff',
            activebackground='#2880b9',
            activeforeground='#ffffff',
            highlightbackground='#2880b9',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='CommandButton2', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnRecordsReport_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.CommandButton2.place(x=scale_x(374), y=scale_y(54), width=scale_x(85), height=scale_y(15))
        self.controls['CommandButton2'] = self.CommandButton2
        # progressmeter: pbMailListProgress
        self.pbMailListProgress_var = tk.IntVar(value=0)
        self.vars['pbMailListProgress'] = self.pbMailListProgress_var
        self.pbMailListProgress = ttk.Progressbar(
            self.window,
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.pbMailListProgress_var,
        )
        self.pbMailListProgress.place(x=scale_x(31), y=scale_y(341), width=scale_x(293), height=scale_y(15))
        self.controls['pbMailListProgress'] = self.pbMailListProgress
        # img: imgGmailEnvelopeLeft
        _photo_imgGmailEnvelopeLeft = load_scaled_photo('imgGmailEnvelopeLeft', scale_x(42), scale_y(31), None)
        if _photo_imgGmailEnvelopeLeft is not None:
            self._images.append(_photo_imgGmailEnvelopeLeft)
        self.imgGmailEnvelopeLeft = tk.Label(
            self.window,
            image=_photo_imgGmailEnvelopeLeft if _photo_imgGmailEnvelopeLeft is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgGmailEnvelopeLeft.place(x=scale_x(6), y=scale_y(3), width=scale_x(42), height=scale_y(31))
        self.controls['imgGmailEnvelopeLeft'] = self.imgGmailEnvelopeLeft
        # text: LabelMsgBar
        self.LabelMsgBar_var = tk.StringVar(value='Ready......................................')
        self.vars['LabelMsgBar'] = self.LabelMsgBar_var
        self.LabelMsgBar = tk.Label(
            self.window,
            textvariable=self.LabelMsgBar_var,
            bg='#ffff00',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='sunken',
        )
        self.LabelMsgBar.place(x=scale_x(133), y=scale_y(22), width=scale_x(355), height=scale_y(13))
        self.controls['LabelMsgBar'] = self.LabelMsgBar
        # button: btnPopulateMailList
        self.btnPopulateMailList = tk.Button(
            self.window,
            text='Populate Mailing List',
            bg='#0052cc',
            fg='#ffffff',
            activebackground='#0052cc',
            activeforeground='#ffffff',
            highlightbackground='#0052cc',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnPopulateMailList', m='vnd.sun.star.script:Standard.modMailingListNav.btnPopulateMailList_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPopulateMailList.place(x=scale_x(465), y=scale_y(213), width=scale_x(120), height=scale_y(15))
        self.controls['btnPopulateMailList'] = self.btnPopulateMailList
        # button: btnRestoreOriginalList
        self.btnRestoreOriginalList = tk.Button(
            self.window,
            text='Restore List',
            bg='#ff972f',
            fg='#000000',
            activebackground='#ff972f',
            activeforeground='#000000',
            highlightbackground='#ff972f',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnRestoreOriginalList', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnRestoreOriginalList_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnRestoreOriginalList.place(x=scale_x(372), y=scale_y(92), width=scale_x(85), height=scale_y(15))
        self.controls['btnRestoreOriginalList'] = self.btnRestoreOriginalList
        # button: btnPrintBatchLtr/Lbl
        self.btnPrintBatchLtr_Lbl = tk.Button(
            self.window,
            text='Print Batch Ltr/Lbl',
            bg='#bbe33d',
            fg='#000000',
            activebackground='#bbe33d',
            activeforeground='#000000',
            highlightbackground='#bbe33d',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPrintBatchLtr/Lbl', m='vnd.sun.star.script:Standard.modPrintMultiLtrLbl.btnPrintMultiLtrLbl_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPrintBatchLtr_Lbl.place(x=scale_x(242), y=scale_y(111), width=scale_x(85), height=scale_y(15))
        self.controls['btnPrintBatchLtr/Lbl'] = self.btnPrintBatchLtr_Lbl
        # button: btnClearRecord
        self.btnClearRecord = tk.Button(
            self.window,
            text='Clear Record',
            bg='#069a2e',
            fg='#ffffff',
            activebackground='#069a2e',
            activeforeground='#ffffff',
            highlightbackground='#069a2e',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnClearRecord', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnClearRecords_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnClearRecord.place(x=scale_x(372), y=scale_y(111), width=scale_x(85), height=scale_y(15))
        self.controls['btnClearRecord'] = self.btnClearRecord
        # button: btnAdd_Click
        self.btnAdd_Click = tk.Button(
            self.window,
            text='Add Record',
            bg='#e8f2a1',
            fg='#000000',
            activebackground='#e8f2a1',
            activeforeground='#000000',
            highlightbackground='#e8f2a1',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnAdd_Click', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnAddRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnAdd_Click.place(x=scale_x(116), y=scale_y(111), width=scale_x(85), height=scale_y(15))
        self.controls['btnAdd_Click'] = self.btnAdd_Click
        # button: btnClearForm_Click
        self.btnClearForm_Click = tk.Button(
            self.window,
            text='Clear Form',
            bg='#ff0000',
            fg='#ffffff',
            activebackground='#ff0000',
            activeforeground='#ffffff',
            highlightbackground='#ff0000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnClearForm_Click', m='vnd.sun.star.script:Standard.modMailingControlPanel.btnClearForm_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnClearForm_Click.place(x=scale_x(502), y=scale_y(54), width=scale_x(85), height=scale_y(15))
        self.controls['btnClearForm_Click'] = self.btnClearForm_Click
        # button: btnReturnAddressConsole
        self.btnReturnAddressConsole = tk.Button(
            self.window,
            text='Return Address Console',
            bg='#0052cc',
            fg='#ffffff',
            activebackground='#0052cc',
            activeforeground='#ffffff',
            highlightbackground='#0052cc',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnReturnAddressConsole', m='vnd.sun.star.script:Standard.modMailingListNav.btnReturnAddressConsole_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnReturnAddressConsole.place(x=scale_x(465), y=scale_y(194), width=scale_x(120), height=scale_y(15))
        self.controls['btnReturnAddressConsole'] = self.btnReturnAddressConsole
        # button: btnTerritoryNotePad
        self.btnTerritoryNotePad = tk.Button(
            self.window,
            text='Territory Notepad',
            bg='#813709',
            fg='#ffffff',
            activebackground='#813709',
            activeforeground='#ffffff',
            highlightbackground='#813709',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnTerritoryNotePad', m='vnd.sun.star.script:Standard.modTerritoryNotepad.OpenTerritoryNotepad?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnTerritoryNotePad.place(x=scale_x(502), y=scale_y(92), width=scale_x(85), height=scale_y(15))
        self.controls['btnTerritoryNotePad'] = self.btnTerritoryNotePad
        # menulist: lstGender
        self.lstGender_var = tk.StringVar()
        self.vars['lstGender'] = self.lstGender_var
        self.lstGender = ttk.Combobox(
            self.window,
            textvariable=self.lstGender_var,
            values=['Male', 'Female', 'Unknown'],
            state='readonly',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self.lstGender.place(x=scale_x(329), y=scale_y(298), width=scale_x(100), height=scale_y(12))
        self.controls['lstGender'] = self.lstGender
        # img: imgGmailEnvelopeRight
        _photo_imgGmailEnvelopeRight = load_scaled_photo('imgGmailEnvelopeRight', scale_x(42), scale_y(31), None)
        if _photo_imgGmailEnvelopeRight is not None:
            self._images.append(_photo_imgGmailEnvelopeRight)
        self.imgGmailEnvelopeRight = tk.Label(
            self.window,
            image=_photo_imgGmailEnvelopeRight if _photo_imgGmailEnvelopeRight is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgGmailEnvelopeRight.place(x=scale_x(570), y=scale_y(3), width=scale_x(42), height=scale_y(31))
        self.controls['imgGmailEnvelopeRight'] = self.imgGmailEnvelopeRight


def main() -> None:
    app = MailingListFormDialog()
    app.run()


if __name__ == '__main__':
    main()
