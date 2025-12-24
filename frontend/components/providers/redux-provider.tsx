"use client";

/**
 * Redux Provider Component
 * Wraps the app with Redux store context
 */
import { Provider } from 'react-redux';
import { store } from '@/lib/store/store';

export function ReduxProvider({ children }: { children: React.ReactNode }) {
  return <Provider store={store}>{children}</Provider>;
}
