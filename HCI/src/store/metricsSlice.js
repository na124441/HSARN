import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import ApiService from './api';

// Async thunk
export const fetchMetrics = createAsyncThunk(
  'metrics/fetchMetrics',
  async (_, { rejectWithValue }) => {
    try {
      const response = await ApiService.fetchMetrics();
      return response.data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const metricsSlice = createSlice({
  name: 'metrics',
  initialState: {
    riskDistribution: [],
    averageRisk: 0,
    averageConfidence: 0,
    loading: false,
    error: null
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchMetrics.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchMetrics.fulfilled, (state, action) => {
        state.loading = false;
        state.riskDistribution = action.payload.riskDistribution;
        state.averageRisk = action.payload.averageRisk;
        state.averageConfidence = action.payload.averageConfidence;
      })
      .addCase(fetchMetrics.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export default metricsSlice.reducer;
