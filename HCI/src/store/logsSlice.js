import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import ApiService from './api';

// Async thunk
export const fetchLogs = createAsyncThunk(
  'logs/fetchLogs',
  async (_, { rejectWithValue }) => {
    try {
      const response = await ApiService.fetchLogs();
      return response.data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const logsSlice = createSlice({
  name: 'logs',
  initialState: {
    items: [],
    loading: false,
    error: null
  },
  reducers: {
    addLog: (state, action) => {
      state.items.unshift(action.payload);
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchLogs.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchLogs.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchLogs.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const { addLog } = logsSlice.actions;
export default logsSlice.reducer;
