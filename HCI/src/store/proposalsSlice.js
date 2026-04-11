// proposalsSlice.js
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import ApiService from './api';

// Async thunks
export const fetchProposals = createAsyncThunk(
  'proposals/fetchProposals',
  async (_, { rejectWithValue }) => {
    try {
      const response = await ApiService.fetchProposals();
      return response.data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const submitResponse = createAsyncThunk(
  'proposals/submitResponse',
  async (responseData, { rejectWithValue }) => {
    try {
      const response = await ApiService.submitResponse(responseData);
      return { ...responseData, response: response.data };
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const triggerEvaluation = createAsyncThunk(
  'proposals/triggerEvaluation',
  async (_, { rejectWithValue }) => {
    try {
      const response = await ApiService.triggerEvaluation();
      return response.data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const proposalsSlice = createSlice({
  name: 'proposals',
  initialState: {
    items: [],
    loading: false,
    error: null,
    lastUpdated: null
  },
  reducers: {
    addProposal: (state, action) => {
      state.items.push(action.payload);
    },
    updateProposal: (state, action) => {
      const index = state.items.findIndex(p => p.id === action.payload.id);
      if (index !== -1) {
        state.items[index] = { ...state.items[index], ...action.payload };
      }
    },
    removeProposal: (state, action) => {
      state.items = state.items.filter(p => p.id !== action.payload);
    },
    clearProposals: (state) => {
      state.items = [];
    }
  },
  extraReducers: (builder) => {
    builder
      // Fetch proposals
      .addCase(fetchProposals.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchProposals.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
        state.lastUpdated = new Date().toISOString();
      })
      .addCase(fetchProposals.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      // Submit response
      .addCase(submitResponse.pending, (state) => {
        state.loading = true;
      })
      .addCase(submitResponse.fulfilled, (state, action) => {
        state.loading = false;
        // Update the proposal with the response
        const index = state.items.findIndex(p => p.id === action.meta.arg.proposal_id);
        if (index !== -1) {
          state.items[index].status = action.meta.arg.response;
        }
      })
      .addCase(submitResponse.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      // Trigger evaluation
      .addCase(triggerEvaluation.fulfilled, (state, action) => {
        // Add new proposal from evaluation
        state.items.unshift({
          id: action.payload.proposal_id,
          action: 'New Evaluation Result',
          risk: Math.random(),
          confidence: Math.random(),
          deadline: new Date(Date.now() + 300000),
          controlMode: 'Assisted',
          status: action.payload.decision
        });
      });
  }
});

export const { addProposal, updateProposal, removeProposal, clearProposals } = proposalsSlice.actions;
export default proposalsSlice.reducer;
