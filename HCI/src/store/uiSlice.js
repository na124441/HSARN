// uiSlice.js
import { createSlice } from '@reduxjs/toolkit';

const uiSlice = createSlice({
  name: 'ui',
  initialState: {
    sidebarOpen: true,
    modalProposalId: null,
    emergencyActive: false,
    notification: null
  },
  reducers: {
    toggleSidebar: (state) => {
      state.sidebarOpen = !state.sidebarOpen;
    },
    openProposalModal: (state, action) => {
      state.modalProposalId = action.payload;
    },
    closeProposalModal: (state) => {
      state.modalProposalId = null;
    },
    activateEmergency: (state) => {
      state.emergencyActive = true;
    },
    deactivateEmergency: (state) => {
      state.emergencyActive = false;
    },
    showNotification: (state, action) => {
      state.notification = action.payload;
    },
    hideNotification: (state) => {
      state.notification = null;
    }
  }
});

export const {
  toggleSidebar,
  openProposalModal,
  closeProposalModal,
  activateEmergency,
  deactivateEmergency,
  showNotification,
  hideNotification
} = uiSlice.actions;

export default uiSlice.reducer;
