"""Converted Tkinter UI for LibreOffice dialog ``TerritoryNotesDialogForm``."""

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


class TerritoryNotesDialogFormDialog(BaseConvertedDialog):
    """Tkinter form converted from ``Dialogs/Standard/TerritoryNotesDialogForm.xml``."""

    DIALOG_NAME = 'TerritoryNotesDialogForm'
    WINDOW_ID = 'TerritoryNotesDialogForm'
    WINDOW_TITLE = 'Territory Field Notes Console'
    DEFAULT_WIDTH = 589
    DEFAULT_HEIGHT = 385
    DEFAULT_BG = '#dee6ef'

    def _build_ui(self) -> None:
        # textfield: TxtTerritoryNotes
        self.TxtTerritoryNotes_var = tk.StringVar(value='Territory Field Notes Console')
        self.vars['TxtTerritoryNotes'] = self.TxtTerritoryNotes_var
        self.TxtTerritoryNotes = tk.Entry(
            self.window,
            textvariable=self.TxtTerritoryNotes_var,
            bg='#000000',
            fg='#ffffff',
            readonlybackground='#000000',
            font=make_font('Liberation Sans', 14, 'Regular'),
            justify='center',
            bd=0,
            highlightthickness=0,
        )
        self.TxtTerritoryNotes.place(x=scale_x(190), y=scale_y(5), width=scale_x(270), height=scale_y(18))
        self.controls['TxtTerritoryNotes'] = self.TxtTerritoryNotes
        # textfield: txtNoteID
        self.txtNoteID_var = tk.StringVar(value='')
        self.vars['txtNoteID'] = self.txtNoteID_var
        self.txtNoteID = tk.Entry(
            self.window,
            textvariable=self.txtNoteID_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
            state='readonly',
        )
        self.txtNoteID.place(x=scale_x(97), y=scale_y(99), width=scale_x(35), height=scale_y(12))
        self.controls['txtNoteID'] = self.txtNoteID
        # text: lblNoteID
        self.lblNoteID_var = tk.StringVar(value='Note ID')
        self.vars['lblNoteID'] = self.lblNoteID_var
        self.lblNoteID = tk.Label(
            self.window,
            textvariable=self.lblNoteID_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblNoteID.place(x=scale_x(28), y=scale_y(99), width=scale_x(35), height=scale_y(12))
        self.controls['lblNoteID'] = self.lblNoteID
        # text: lblNoteDate
        self.lblNoteDate_var = tk.StringVar(value='Note Date')
        self.vars['lblNoteDate'] = self.lblNoteDate_var
        self.lblNoteDate = tk.Label(
            self.window,
            textvariable=self.lblNoteDate_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblNoteDate.place(x=scale_x(152), y=scale_y(98), width=scale_x(37), height=scale_y(12))
        self.controls['lblNoteDate'] = self.lblNoteDate
        # text: lblItemNumber
        self.lblItemNumber_var = tk.StringVar(value='Item Number')
        self.vars['lblItemNumber'] = self.lblItemNumber_var
        self.lblItemNumber = tk.Label(
            self.window,
            textvariable=self.lblItemNumber_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblItemNumber.place(x=scale_x(284), y=scale_y(98), width=scale_x(53), height=scale_y(12))
        self.controls['lblItemNumber'] = self.lblItemNumber
        # text: lblRecipientName
        self.lblRecipientName_var = tk.StringVar(value='RecipientName')
        self.vars['lblRecipientName'] = self.lblRecipientName_var
        self.lblRecipientName = tk.Label(
            self.window,
            textvariable=self.lblRecipientName_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblRecipientName.place(x=scale_x(28), y=scale_y(120), width=scale_x(65), height=scale_y(12))
        self.controls['lblRecipientName'] = self.lblRecipientName
        # textfield: txtRecipientName
        self.txtRecipientName_var = tk.StringVar(value='')
        self.vars['txtRecipientName'] = self.txtRecipientName_var
        self.txtRecipientName = tk.Entry(
            self.window,
            textvariable=self.txtRecipientName_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
            state='readonly',
        )
        self.txtRecipientName.place(x=scale_x(97), y=scale_y(118), width=scale_x(165), height=scale_y(12))
        self.controls['txtRecipientName'] = self.txtRecipientName
        # text: lblStreetAddress
        self.lblStreetAddress_var = tk.StringVar(value='Street Address')
        self.vars['lblStreetAddress'] = self.lblStreetAddress_var
        self.lblStreetAddress = tk.Label(
            self.window,
            textvariable=self.lblStreetAddress_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblStreetAddress.place(x=scale_x(272), y=scale_y(118), width=scale_x(65), height=scale_y(12))
        self.controls['lblStreetAddress'] = self.lblStreetAddress
        # textfield: txtStreetAddress
        self.txtStreetAddress_var = tk.StringVar(value='')
        self.vars['txtStreetAddress'] = self.txtStreetAddress_var
        self.txtStreetAddress = tk.Entry(
            self.window,
            textvariable=self.txtStreetAddress_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
            state='readonly',
        )
        self.txtStreetAddress.place(x=scale_x(346), y=scale_y(117), width=scale_x(215), height=scale_y(12))
        self.controls['txtStreetAddress'] = self.txtStreetAddress
        # text: lblInitialRemarks
        self.lblInitialRemarks_var = tk.StringVar(value='Initial Remarks')
        self.vars['lblInitialRemarks'] = self.lblInitialRemarks_var
        self.lblInitialRemarks = tk.Label(
            self.window,
            textvariable=self.lblInitialRemarks_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblInitialRemarks.place(x=scale_x(28), y=scale_y(145), width=scale_x(65), height=scale_y(12))
        self.controls['lblInitialRemarks'] = self.lblInitialRemarks
        # textfield: txtInitialRemarks
        self.txtInitialRemarks = tk.Text(
            self.window,
            bg='#ffffff',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            bd=1,
            wrap='word',
        )
        self.txtInitialRemarks.configure(state='disabled')
        self.txtInitialRemarks.place(x=scale_x(97), y=scale_y(137), width=scale_x(399), height=scale_y(24))
        self.controls['txtInitialRemarks'] = self.txtInitialRemarks
        # text: lblTypeOfContact
        self.lblTypeOfContact_var = tk.StringVar(value='Type of Contact')
        self.vars['lblTypeOfContact'] = self.lblTypeOfContact_var
        self.lblTypeOfContact = tk.Label(
            self.window,
            textvariable=self.lblTypeOfContact_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblTypeOfContact.place(x=scale_x(26), y=scale_y(204), width=scale_x(65), height=scale_y(13))
        self.controls['lblTypeOfContact'] = self.lblTypeOfContact
        # combobox: cbTypeOfContact
        self.cbTypeOfContact_var = tk.StringVar()
        self.vars['cbTypeOfContact'] = self.cbTypeOfContact_var
        self.cbTypeOfContact = ttk.Combobox(
            self.window,
            textvariable=self.cbTypeOfContact_var,
            values=['Letter response', 'Face-to-Face', 'Phone Call'],
            state='normal',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self.cbTypeOfContact.place(x=scale_x(97), y=scale_y(202), width=scale_x(110), height=scale_y(12))
        self.controls['cbTypeOfContact'] = self.cbTypeOfContact
        # text: lblLanguagePref
        self.lblLanguagePref_var = tk.StringVar(value='Language Pref')
        self.vars['lblLanguagePref'] = self.lblLanguagePref_var
        self.lblLanguagePref = tk.Label(
            self.window,
            textvariable=self.lblLanguagePref_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblLanguagePref.place(x=scale_x(25), y=scale_y(224), width=scale_x(65), height=scale_y(13))
        self.controls['lblLanguagePref'] = self.lblLanguagePref
        # text: lblLiteraturePlaced
        self.lblLiteraturePlaced_var = tk.StringVar(value='Literature Placed')
        self.vars['lblLiteraturePlaced'] = self.lblLiteraturePlaced_var
        self.lblLiteraturePlaced = tk.Label(
            self.window,
            textvariable=self.lblLiteraturePlaced_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblLiteraturePlaced.place(x=scale_x(25), y=scale_y(243), width=scale_x(65), height=scale_y(13))
        self.controls['lblLiteraturePlaced'] = self.lblLiteraturePlaced
        # textfield:  txtLanguagePref
        self._txtLanguagePref_var = tk.StringVar(value='')
        self.vars[' txtLanguagePref'] = self._txtLanguagePref_var
        self._txtLanguagePref = tk.Entry(
            self.window,
            textvariable=self._txtLanguagePref_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self._txtLanguagePref.place(x=scale_x(97), y=scale_y(222), width=scale_x(85), height=scale_y(12))
        self.controls[' txtLanguagePref'] = self._txtLanguagePref
        # textfield: txtLituraturePlaced
        self.txtLituraturePlaced_var = tk.StringVar(value='')
        self.vars['txtLituraturePlaced'] = self.txtLituraturePlaced_var
        self.txtLituraturePlaced = tk.Entry(
            self.window,
            textvariable=self.txtLituraturePlaced_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtLituraturePlaced.place(x=scale_x(97), y=scale_y(241), width=scale_x(115), height=scale_y(12))
        self.controls['txtLituraturePlaced'] = self.txtLituraturePlaced
        # text: lblFollowUpDate
        self.lblFollowUpDate_var = tk.StringVar(value='Follow Up Date')
        self.vars['lblFollowUpDate'] = self.lblFollowUpDate_var
        self.lblFollowUpDate = tk.Label(
            self.window,
            textvariable=self.lblFollowUpDate_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblFollowUpDate.place(x=scale_x(252), y=scale_y(204), width=scale_x(65), height=scale_y(13))
        self.controls['lblFollowUpDate'] = self.lblFollowUpDate
        # textfield: txtFollowUpDate
        self.txtFollowUpDate_var = tk.StringVar(value='')
        self.vars['txtFollowUpDate'] = self.txtFollowUpDate_var
        self.txtFollowUpDate = tk.Entry(
            self.window,
            textvariable=self.txtFollowUpDate_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtFollowUpDate.place(x=scale_x(324), y=scale_y(202), width=scale_x(75), height=scale_y(12))
        self.controls['txtFollowUpDate'] = self.txtFollowUpDate
        # text: lblPublisher
        self.lblPublisher_var = tk.StringVar(value='Publisher')
        self.vars['lblPublisher'] = self.lblPublisher_var
        self.lblPublisher = tk.Label(
            self.window,
            textvariable=self.lblPublisher_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblPublisher.place(x=scale_x(252), y=scale_y(224), width=scale_x(65), height=scale_y(13))
        self.controls['lblPublisher'] = self.lblPublisher
        # text: lblStatusMsg
        self.lblStatusMsg_var = tk.StringVar(value='Ready.............................................')
        self.vars['lblStatusMsg'] = self.lblStatusMsg_var
        self.lblStatusMsg = tk.Label(
            self.window,
            textvariable=self.lblStatusMsg_var,
            bg='#ffff00',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblStatusMsg.place(x=scale_x(102), y=scale_y(351), width=scale_x(390), height=scale_y(14))
        self.controls['lblStatusMsg'] = self.lblStatusMsg
        # Hidden zero-sized control from XML: 'Label2' (text, 0x2)
        self.Label2 = None
        # titledbox: grpFieldNotesButtons
        self.grpFieldNotesButtons = tk.LabelFrame(
            self.window,
            text='Field Action Buttons ',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self._group_boxes.append(self.grpFieldNotesButtons)
        self.grpFieldNotesButtons.place(x=scale_x(19), y=scale_y(23), width=scale_x(384), height=scale_y(52))
        self.controls['grpFieldNotesButtons'] = self.grpFieldNotesButtons
        # text: lblFieldNotes
        self.lblFieldNotes_var = tk.StringVar(value='Field Notes')
        self.vars['lblFieldNotes'] = self.lblFieldNotes_var
        self.lblFieldNotes = tk.Label(
            self.window,
            textvariable=self.lblFieldNotes_var,
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
            anchor='w',
            justify='left',
            bd=1,
            relief='flat',
        )
        self.lblFieldNotes.place(x=scale_x(25), y=scale_y(262), width=scale_x(65), height=scale_y(13))
        self.controls['lblFieldNotes'] = self.lblFieldNotes
        # titledbox: grpEditableFieldNote
        self.grpEditableFieldNote = tk.LabelFrame(
            self.window,
            text='Editable Field Note Controls',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self._group_boxes.append(self.grpEditableFieldNote)
        self.grpEditableFieldNote.place(x=scale_x(19), y=scale_y(184), width=scale_x(551), height=scale_y(191))
        self.controls['grpEditableFieldNote'] = self.grpEditableFieldNote
        # button: btnPrevNote
        self.btnPrevNote = tk.Button(
            self.window,
            text='Previous Note',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPrevNote', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnPrevNote_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPrevNote.place(x=scale_x(26), y=scale_y(36), width=scale_x(70), height=scale_y(15))
        self.controls['btnPrevNote'] = self.btnPrevNote
        # button: btnNextNote
        self.btnNextNote = tk.Button(
            self.window,
            text='Next Note',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnNextNote', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnNextNote_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnNextNote.place(x=scale_x(101), y=scale_y(36), width=scale_x(70), height=scale_y(15))
        self.controls['btnNextNote'] = self.btnNextNote
        # button: btnPreviewNotes
        self.btnPreviewNotes = tk.Button(
            self.window,
            text='Preview Notes',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPreviewNotes', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnPreviewNotes_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPreviewNotes.place(x=scale_x(101), y=scale_y(56), width=scale_x(70), height=scale_y(15))
        self.controls['btnPreviewNotes'] = self.btnPreviewNotes
        # button: btnPrintNotes
        self.btnPrintNotes = tk.Button(
            self.window,
            text='Print Notes',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnPrintNotes', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnPrintNotes_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnPrintNotes.place(x=scale_x(176), y=scale_y(56), width=scale_x(70), height=scale_y(15))
        self.controls['btnPrintNotes'] = self.btnPrintNotes
        # button: btnEmailNotes
        self.btnEmailNotes = tk.Button(
            self.window,
            text='Email Notes',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnEmailNotes', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnPrintNotes_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnEmailNotes.place(x=scale_x(251), y=scale_y(56), width=scale_x(70), height=scale_y(15))
        self.controls['btnEmailNotes'] = self.btnEmailNotes
        # button: btnCloseNotes
        self.btnCloseNotes = tk.Button(
            self.window,
            text='Close Notes',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnCloseNotes', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnCloseNotes_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnCloseNotes.place(x=scale_x(326), y=scale_y(56), width=scale_x(70), height=scale_y(15))
        self.controls['btnCloseNotes'] = self.btnCloseNotes
        # button: btnSaveNote
        self.btnSaveNote = tk.Button(
            self.window,
            text='Save Notes',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnSaveNote', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnSaveNote_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnSaveNote.place(x=scale_x(251), y=scale_y(36), width=scale_x(70), height=scale_y(15))
        self.controls['btnSaveNote'] = self.btnSaveNote
        # button: btnAddNote
        self.btnAddNote = tk.Button(
            self.window,
            text='Add Notes',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnAddNote', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnAddNote_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnAddNote.place(x=scale_x(176), y=scale_y(36), width=scale_x(70), height=scale_y(15))
        self.controls['btnAddNote'] = self.btnAddNote
        # button: btnUpdateNote
        self.btnUpdateNote = tk.Button(
            self.window,
            text='Update Notes',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnUpdateNote', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnUpdateNote_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnUpdateNote.place(x=scale_x(326), y=scale_y(36), width=scale_x(70), height=scale_y(15))
        self.controls['btnUpdateNote'] = self.btnUpdateNote
        # button: btnSearchNotes
        self.btnSearchNotes = tk.Button(
            self.window,
            text='Search Notes',
            bg='#355269',
            fg='#ffffff',
            activebackground='#355269',
            activeforeground='#ffffff',
            highlightbackground='#355269',
            font=make_font('Liberation Sans', 13, 'Bold'),
            command=lambda cid='btnSearchNotes', m='vnd.sun.star.script:Standard.modTerritoryNotepad.btnSearchNotes_Click?language=Basic&location=document': self.on_macro_event(cid, 'on-performaction', m),
        )
        self.btnSearchNotes.place(x=scale_x(26), y=scale_y(56), width=scale_x(70), height=scale_y(15))
        self.controls['btnSearchNotes'] = self.btnSearchNotes
        # textfield: txtPublisher
        self.txtPublisher_var = tk.StringVar(value='')
        self.vars['txtPublisher'] = self.txtPublisher_var
        self.txtPublisher = tk.Entry(
            self.window,
            textvariable=self.txtPublisher_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtPublisher.place(x=scale_x(324), y=scale_y(222), width=scale_x(110), height=scale_y(12))
        self.controls['txtPublisher'] = self.txtPublisher
        # textfield: txtFieldNotes
        self.txtFieldNotes = tk.Text(
            self.window,
            bg='#ffffff',
            fg='#000000',
            font=make_font(None, None, None),
            bd=1,
            wrap='word',
        )
        self.txtFieldNotes.place(x=scale_x(97), y=scale_y(260), width=scale_x(399), height=scale_y(75))
        self.controls['txtFieldNotes'] = self.txtFieldNotes
        # textfield: txtNoteDate
        self.txtNoteDate_var = tk.StringVar(value='')
        self.vars['txtNoteDate'] = self.txtNoteDate_var
        self.txtNoteDate = tk.Entry(
            self.window,
            textvariable=self.txtNoteDate_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font(None, None, None),
            justify='left',
            bd=1,
        )
        self.txtNoteDate.place(x=scale_x(196), y=scale_y(98), width=scale_x(65), height=scale_y(12))
        self.controls['txtNoteDate'] = self.txtNoteDate
        # textfield: txtItemNum
        self.txtItemNum_var = tk.StringVar(value='')
        self.vars['txtItemNum'] = self.txtItemNum_var
        self.txtItemNum = tk.Entry(
            self.window,
            textvariable=self.txtItemNum_var,
            bg='#ffffff',
            fg='#000000',
            readonlybackground='#ffffff',
            font=make_font('Liberation Sans', 13, 'Bold'),
            justify='left',
            bd=1,
            state='readonly',
        )
        self.txtItemNum.place(x=scale_x(345), y=scale_y(98), width=scale_x(35), height=scale_y(12))
        self.controls['txtItemNum'] = self.txtItemNum
        # titledbox: grpHeaderReferenceLabels
        self.grpHeaderReferenceLabels = tk.LabelFrame(
            self.window,
            text='Header Reference Labels',
            bg='#dee6ef',
            fg='#000000',
            font=make_font('Liberation Sans', 13, 'Bold'),
        )
        self._group_boxes.append(self.grpHeaderReferenceLabels)
        self.grpHeaderReferenceLabels.place(x=scale_x(19), y=scale_y(80), width=scale_x(551), height=scale_y(95))
        self.controls['grpHeaderReferenceLabels'] = self.grpHeaderReferenceLabels
        # img: imgNotepad_Right
        _photo_imgNotepad_Right = load_scaled_photo('imgNotepad_Right', scale_x(53), scale_y(48), None)
        if _photo_imgNotepad_Right is not None:
            self._images.append(_photo_imgNotepad_Right)
        self.imgNotepad_Right = tk.Label(
            self.window,
            image=_photo_imgNotepad_Right if _photo_imgNotepad_Right is not None else '',
            bg='#dee6ef',
            bd=0,
        )
        self.imgNotepad_Right.place(x=scale_x(535), y=scale_y(3), width=scale_x(53), height=scale_y(48))
        self.controls['imgNotepad_Right'] = self.imgNotepad_Right


def main() -> None:
    app = TerritoryNotesDialogFormDialog()
    app.run()


if __name__ == '__main__':
    main()
