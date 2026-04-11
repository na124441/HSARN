// resourcesSlice.js
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import ApiService from './api';

// Async thunk
export const fetchResources = createAsyncThunk(
  'resources/fetchResources',
  async (_, { rejectWithValue }) => {
    try {
      const response = await ApiService.fetchResources();
      return response.data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const resourcesSlice = createSlice({
  name: 'resources',
  initialState: {
    items: [],
    selectedResource: null,
    loading: false,
    error: null
  },
  reducers: {
    selectResource: (state, action) => {
      state.selectedResource = action.payload;
    },
    updateResource: (state, action) => {
      const index = state.items.findIndex(r => r.id === action.payload.id);
      if (index !== -1) {
        state.items[index] = { ...state.items[index], ...action.payload };
      }
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchResources.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchResources.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchResources.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const { selectResource, updateResource } = resourcesSlice.actions;
export default resourcesSlice.reducer;
