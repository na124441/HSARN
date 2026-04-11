// index.js
import { configureStore } from '@reduxjs/toolkit';
import proposalsReducer from './proposalsSlice';
import resourcesReducer from './resourcesSlice';
import authoritiesReducer from './authoritiesSlice';
import logsReducer from './logsSlice';
import metricsReducer from './metricsSlice';
import uiReducer from './uiSlice';

export const store = configureStore({
  reducer: {
    proposals: proposalsReducer,
    resources: resourcesReducer,
    authorities: authoritiesReducer,
    logs: logsReducer,
    metrics: metricsReducer,
    ui: uiReducer
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST'],
      },
    }),
});

export default store;
