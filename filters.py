"""Page-local filter widgets that stay usable when the global filters change."""
import streamlit as st


def select_all(label, options, key_prefix, help=None):
    """Show a multiselect with every option selected.

    Streamlit keeps a widget's old value when its options shrink (for example after a
    global filter is changed). The old selection is then dropped and the page looks
    empty. Including the options in the widget key gives a fresh, fully selected
    widget whenever the available options change.
    """
    options = list(options)
    signature = "|".join(str(option) for option in options)
    return st.multiselect(label, options, default=options, key=f"{key_prefix}::{signature}", help=help)
