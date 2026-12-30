"""Converted Tkinter UI for LibreOffice dialog ``ReturnAddressDialogForm``."""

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


class ReturnAddressDialogFormDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/ReturnAddressDialogForm.xml``."""

    DIALOG_NAME = 'ReturnAddressDialogForm'
    WINDOW_ID = 'dlgReturnAddressDialog'
    WINDOW_TITLE = 'Return Address Dialog Form'
    DEFAULT_WIDTH = 627
    DEFAULT_HEIGHT = 275
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # img: imgGreenGmailEnvelope
        _photo_imgGreenGmailEnvelope = load_scaled_photo('imgGreenGmailEnvelope', scale_x(63), scale_y(46), None)
        if _photo_imgGreenGmailEnvelope is not None:
            self._images.append(_photo_imgGreenGmailEnvelope)
        self.imgGreenGmailEnvelope = tk.Label(
            self.window,
            image=_photo_imgGreenGmailEnvelope if _photo_imgGreenGmailEnvelope is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgGreenGmailEnvelope.place(x=scale_x(7), y=scale_y(5), width=scale_x(63), height=scale_y(46))
        self.controls['imgGreenGmailEnvelope'] = self.imgGreenGmailEnvelope
        # text: lblReturnAddressActionsConsole
        self.lblReturnAddressActionsConsole_var = tk.StringVar(value='Return Address Actions Console')
        self.vars['lblReturnAddressActionsConsole'] = self.lblReturnAddressActionsConsole_var
        self.lblReturnAddressActionsConsole = tk.Label(
            self.window,
            textvariable=self.lblReturnAddressActionsConsole_var,
            bg='#000000',
            fg='#ffffff',
            font=make_font('Liberation Sans', 16, 'Bold'),
            anchor='center',
            justify='center',
            bd=1,
            relief='flat',
        )
        self.lblReturnAddressActionsConsole.place(x=scale_x(87), y=scale_y(5), width=scale_x(520), height=scale_y(19))
        self.controls['lblReturnAddressActionsConsole'] = self.lblReturnAddressActionsConsole
        # text: lblOrgName
        self.lblOrgName_var = tk.StringVar(value='Organization / Facility')
        self.vars['lblOrgName'] = self.lblOrgName_var
        self.lblOrgName = tk.Label(
            self.window,
            textvariable=self.lblOrgName_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblOrgName.place(x=scale_x(34), y=scale_y(74), width=scale_x(97), height=scale_y(15))
        self.controls['lblOrgName'] = self.lblOrgName
        # text: lblContactName
        self.lblContactName_var = tk.StringVar(value='Contact Name')
        self.vars['lblContactName'] = self.lblContactName_var
        self.lblContactName = tk.Label(
            self.window,
            textvariable=self.lblContactName_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblContactName.place(x=scale_x(34), y=scale_y(95), width=scale_x(97), height=scale_y(15))
        self.controls['lblContactName'] = self.lblContactName
        # Hidden zero-sized control from XML: 'Label2' (text, 0x2)
        self.Label2 = None
        # text: lblPhoneNumber
        self.lblPhoneNumber_var = tk.StringVar(value='Phone Number')
        self.vars['lblPhoneNumber'] = self.lblPhoneNumber_var
        self.lblPhoneNumber = tk.Label(
            self.window,
            textvariable=self.lblPhoneNumber_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblPhoneNumber.place(x=scale_x(34), y=scale_y(116), width=scale_x(97), height=scale_y(15))
        self.controls['lblPhoneNumber'] = self.lblPhoneNumber
        # textfield: txtPhoneNumber
        self.txtPhoneNumber_var = tk.StringVar(value='')
        self.vars['txtPhoneNumber'] = self.txtPhoneNumber_var
        self.txtPhoneNumber = tk.Entry(
            self.window,
            textvariable=self.txtPhoneNumber_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtPhoneNumber.place(x=scale_x(140), y=scale_y(116), width=scale_x(160), height=scale_y(15))
        self.controls['txtPhoneNumber'] = self.txtPhoneNumber
        # titledbox: grpSenderDetails
        self.grpSenderDetails = tk.LabelFrame(
            self.window,
            text='Sender Information',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 15, 'Bold'),
        )
        self._group_boxes.append(self.grpSenderDetails)
        self.grpSenderDetails.place(x=scale_x(21), y=scale_y(58), width=scale_x(288), height=scale_y(85))
        self.controls['grpSenderDetails'] = self.grpSenderDetails
        # text: lblStreet
        self.lblStreet_var = tk.StringVar(value='Primary Street Address')
        self.vars['lblStreet'] = self.lblStreet_var
        self.lblStreet = tk.Label(
            self.window,
            textvariable=self.lblStreet_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblStreet.place(x=scale_x(328), y=scale_y(79), width=scale_x(100), height=scale_y(12))
        self.controls['lblStreet'] = self.lblStreet
        # text: lblAddressLine2
        self.lblAddressLine2_var = tk.StringVar(value='Apt / PO Box / Suite')
        self.vars['lblAddressLine2'] = self.lblAddressLine2_var
        self.lblAddressLine2 = tk.Label(
            self.window,
            textvariable=self.lblAddressLine2_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblAddressLine2.place(x=scale_x(328), y=scale_y(104), width=scale_x(100), height=scale_y(15))
        self.controls['lblAddressLine2'] = self.lblAddressLine2
        # text: lblCity
        self.lblCity_var = tk.StringVar(value='City')
        self.vars['lblCity'] = self.lblCity_var
        self.lblCity = tk.Label(
            self.window,
            textvariable=self.lblCity_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblCity.place(x=scale_x(328), y=scale_y(129), width=scale_x(100), height=scale_y(15))
        self.controls['lblCity'] = self.lblCity
        # text: lblState
        self.lblState_var = tk.StringVar(value='State')
        self.vars['lblState'] = self.lblState_var
        self.lblState = tk.Label(
            self.window,
            textvariable=self.lblState_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblState.place(x=scale_x(328), y=scale_y(154), width=scale_x(100), height=scale_y(15))
        self.controls['lblState'] = self.lblState
        # text: lblZip
        self.lblZip_var = tk.StringVar(value='Zipcode')
        self.vars['lblZip'] = self.lblZip_var
        self.lblZip = tk.Label(
            self.window,
            textvariable=self.lblZip_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 14, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblZip.place(x=scale_x(328), y=scale_y(179), width=scale_x(100), height=scale_y(15))
        self.controls['lblZip'] = self.lblZip
        # titledbox: grpAddressDetails
        self.grpAddressDetails = tk.LabelFrame(
            self.window,
            text='Locations & Mailing Address',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 15, 'Bold'),
        )
        self._group_boxes.append(self.grpAddressDetails)
        self.grpAddressDetails.place(x=scale_x(317), y=scale_y(59), width=scale_x(288), height=scale_y(151))
        self.controls['grpAddressDetails'] = self.grpAddressDetails
        # titledbox: grpSystemStatusProgress
        self.grpSystemStatusProgress = tk.LabelFrame(
            self.window,
            text='System Status Progress',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 15, 'Bold'),
        )
        self._group_boxes.append(self.grpSystemStatusProgress)
        self.grpSystemStatusProgress.place(x=scale_x(20), y=scale_y(153), width=scale_x(288), height=scale_y(57))
        self.controls['grpSystemStatusProgress'] = self.grpSystemStatusProgress
        # titledbox: grpReturnAddressActionBtn
        self.grpReturnAddressActionBtn = tk.LabelFrame(
            self.window,
            text='Action Buttons',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 15, 'Bold'),
        )
        self._group_boxes.append(self.grpReturnAddressActionBtn)
        self.grpReturnAddressActionBtn.place(x=scale_x(20), y=scale_y(219), width=scale_x(585), height=scale_y(46))
        self.controls['grpReturnAddressActionBtn'] = self.grpReturnAddressActionBtn
        # Hidden zero-sized control from XML: 'FrameControl1' (titledbox, 2x0)
        self.FrameControl1 = None
        # button: btnPreviousRecord
        self.btnPreviousRecord = tk.Button(
            self.window,
            text='Previous Record',
            bg='#468a1a',
            fg='#ffffff',
            activebackground='#468a1a',
            activeforeground='#ffffff',
            highlightbackground='#468a1a',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnPreviousRecord', m='vnd.sun.star.script:Standard.modReturnAddresss.btnPreviousRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPreviousRecord.place(x=scale_x(36), y=scale_y(238), width=scale_x(83), height=scale_y(15))
        self.controls['btnPreviousRecord'] = self.btnPreviousRecord
        # button: btnNewRecord
        self.btnNewRecord = tk.Button(
            self.window,
            text='New Record',
            bg='#468a1a',
            fg='#ffffff',
            activebackground='#468a1a',
            activeforeground='#ffffff',
            highlightbackground='#468a1a',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnNewRecord', m='vnd.sun.star.script:Standard.modReturnAddresss.btnNewRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnNewRecord.place(x=scale_x(224), y=scale_y(238), width=scale_x(83), height=scale_y(15))
        self.controls['btnNewRecord'] = self.btnNewRecord
        # button: btnSaveRecord
        self.btnSaveRecord = tk.Button(
            self.window,
            text='Save Record',
            bg='#468a1a',
            fg='#ffffff',
            activebackground='#468a1a',
            activeforeground='#ffffff',
            highlightbackground='#468a1a',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnSaveRecord', m='vnd.sun.star.script:Standard.modReturnAddresss.btnSaveRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnSaveRecord.place(x=scale_x(316), y=scale_y(238), width=scale_x(83), height=scale_y(15))
        self.controls['btnSaveRecord'] = self.btnSaveRecord
        # button: btnCloseRecord
        self.btnCloseRecord = tk.Button(
            self.window,
            text='Close Record',
            bg='#468a1a',
            fg='#ffffff',
            activebackground='#468a1a',
            activeforeground='#ffffff',
            highlightbackground='#468a1a',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnCloseRecord', m='vnd.sun.star.script:Standard.modReturnAddresss.btnCloseRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnCloseRecord.place(x=scale_x(502), y=scale_y(238), width=scale_x(83), height=scale_y(15))
        self.controls['btnCloseRecord'] = self.btnCloseRecord
        # button: btnNextRecord
        self.btnNextRecord = tk.Button(
            self.window,
            text='Next Record',
            bg='#468a1a',
            fg='#ffffff',
            activebackground='#468a1a',
            activeforeground='#ffffff',
            highlightbackground='#468a1a',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnNextRecord', m='vnd.sun.star.script:Standard.modReturnAddresss.btnNextRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnNextRecord.place(x=scale_x(129), y=scale_y(238), width=scale_x(83), height=scale_y(15))
        self.controls['btnNextRecord'] = self.btnNextRecord
        # button: btnDeleteRecord
        self.btnDeleteRecord = tk.Button(
            self.window,
            text='Delete Record',
            bg='#468a1a',
            fg='#ffffff',
            activebackground='#468a1a',
            activeforeground='#ffffff',
            highlightbackground='#468a1a',
            font=make_font('Liberation Sans', 14, 'Bold'),
            command=lambda cid='btnDeleteRecord', m='vnd.sun.star.script:Standard.modReturnAddresss.btnDeleteRecord_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnDeleteRecord.place(x=scale_x(409), y=scale_y(238), width=scale_x(83), height=scale_y(15))
        self.controls['btnDeleteRecord'] = self.btnDeleteRecord
        # textfield: txtOrganization
        self.txtOrganization_var = tk.StringVar(value='')
        self.vars['txtOrganization'] = self.txtOrganization_var
        self.txtOrganization = tk.Entry(
            self.window,
            textvariable=self.txtOrganization_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtOrganization.place(x=scale_x(140), y=scale_y(74), width=scale_x(160), height=scale_y(15))
        self.controls['txtOrganization'] = self.txtOrganization
        # textfield: txtContactName
        self.txtContactName_var = tk.StringVar(value='')
        self.vars['txtContactName'] = self.txtContactName_var
        self.txtContactName = tk.Entry(
            self.window,
            textvariable=self.txtContactName_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtContactName.place(x=scale_x(140), y=scale_y(95), width=scale_x(160), height=scale_y(15))
        self.controls['txtContactName'] = self.txtContactName
        # textfield: txtStreetAddress
        self.txtStreetAddress_var = tk.StringVar(value='')
        self.vars['txtStreetAddress'] = self.txtStreetAddress_var
        self.txtStreetAddress = tk.Entry(
            self.window,
            textvariable=self.txtStreetAddress_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtStreetAddress.place(x=scale_x(433), y=scale_y(79), width=scale_x(160), height=scale_y(15))
        self.controls['txtStreetAddress'] = self.txtStreetAddress
        # textfield: txtAptSuiteUnit
        self.txtAptSuiteUnit_var = tk.StringVar(value='')
        self.vars['txtAptSuiteUnit'] = self.txtAptSuiteUnit_var
        self.txtAptSuiteUnit = tk.Entry(
            self.window,
            textvariable=self.txtAptSuiteUnit_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtAptSuiteUnit.place(x=scale_x(433), y=scale_y(104), width=scale_x(160), height=scale_y(15))
        self.controls['txtAptSuiteUnit'] = self.txtAptSuiteUnit
        # textfield: txtCity
        self.txtCity_var = tk.StringVar(value='')
        self.vars['txtCity'] = self.txtCity_var
        self.txtCity = tk.Entry(
            self.window,
            textvariable=self.txtCity_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtCity.place(x=scale_x(433), y=scale_y(129), width=scale_x(160), height=scale_y(15))
        self.controls['txtCity'] = self.txtCity
        # textfield: txtState
        self.txtState_var = tk.StringVar(value='')
        self.vars['txtState'] = self.txtState_var
        self.txtState = tk.Entry(
            self.window,
            textvariable=self.txtState_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtState.place(x=scale_x(433), y=scale_y(154), width=scale_x(160), height=scale_y(15))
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
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtZipcode.place(x=scale_x(433), y=scale_y(179), width=scale_x(160), height=scale_y(15))
        self.controls['txtZipcode'] = self.txtZipcode
        # text: lblStatusMsg
        self.lblStatusMsg_var = tk.StringVar(value='Ready.....................')
        self.vars['lblStatusMsg'] = self.lblStatusMsg_var
        self.lblStatusMsg = tk.Label(
            self.window,
            textvariable=self.lblStatusMsg_var,
            bg='#ffffd7',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblStatusMsg.place(x=scale_x(24), y=scale_y(189), width=scale_x(280), height=scale_y(15))
        self.controls['lblStatusMsg'] = self.lblStatusMsg
        # progressmeter: pbReturnAddrProgress
        self.pbReturnAddrProgress_var = tk.IntVar(value=0)
        self.vars['pbReturnAddrProgress'] = self.pbReturnAddrProgress_var
        self.pbReturnAddrProgress = ttk.Progressbar(
            self.window,
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.pbReturnAddrProgress_var,
        )
        self.pbReturnAddrProgress.place(x=scale_x(24), y=scale_y(168), width=scale_x(280), height=scale_y(13))
        self.controls['pbReturnAddrProgress'] = self.pbReturnAddrProgress


def main() -> None:
    app = ReturnAddressDialogFormDialog()
    app.run()


if __name__ == '__main__':
    main()
