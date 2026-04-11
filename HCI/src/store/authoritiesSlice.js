import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import ApiService from './api';

// Async thunk
export const fetchAuthorities = createAsyncThunk(
  'authorities/fetchAuthorities',
  async (_, { rejectWithValue }) => {
    try {
      const response = await ApiService.fetchAuthorities();
      return response.data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const authoritiesSlice = createSlice({
  name: 'authorities',
  initialState: {
    items: [],
    loading: false,
    error: null
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchAuthorities.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAuthorities.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchAuthorities.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export default authoritiesSlice.reducer;
