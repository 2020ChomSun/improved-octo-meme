"""Converted Tkinter GUI modules for LibreOffice dialogs."""

from .metadata import DIALOG_REGISTRY, LIBRARY_METADATA
from .full_setup_wizard import FullSetupWizardDialog
from .mailing_list_form import MailingListFormDialog
from .return_address_dialog_form import ReturnAddressDialogFormDialog
from .shutdown_dialog_form import ShutdownDialogFormDialog
from .retention_warning import RetentionWarningDialog
from .preview_tabs_form import PreviewTabsFormDialog
from .start_up_wizard import StartUpWizardDialog
from .setup_dialog_form import SetupDialogFormDialog
from .territory_notes_dialog_form import TerritoryNotesDialogFormDialog

DIALOG_CLASSES = {
    'FullSetupWizard': FullSetupWizardDialog,
    'MailingListForm': MailingListFormDialog,
    'ReturnAddressDialogForm': ReturnAddressDialogFormDialog,
    'ShutdownDialogForm': ShutdownDialogFormDialog,
    'RetentionWarning': RetentionWarningDialog,
    'PreviewTabsForm': PreviewTabsFormDialog,
    'StartUpWizard': StartUpWizardDialog,
    'SetupDialogForm': SetupDialogFormDialog,
    'TerritoryNotesDialogForm': TerritoryNotesDialogFormDialog,
}

__all__ = ['DIALOG_REGISTRY', 'LIBRARY_METADATA', 'DIALOG_CLASSES', 'FullSetupWizardDialog', 'MailingListFormDialog', 'ReturnAddressDialogFormDialog', 'ShutdownDialogFormDialog', 'RetentionWarningDialog', 'PreviewTabsFormDialog', 'StartUpWizardDialog', 'SetupDialogFormDialog', 'TerritoryNotesDialogFormDialog']
