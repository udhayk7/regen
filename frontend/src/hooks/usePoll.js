/**
 * Custom hook for polling data from an API endpoint
 * Handles automatic polling, cleanup, and error states
 */
import { useState, useEffect, useCallback, useRef } from 'react';

/**
 * Hook for polling data from an API endpoint
 * 
 * @param {Function} fetchFunction - The API function to call
 * @param {number} interval - Polling interval in milliseconds
 * @param {Array} dependencies - Optional dependencies to trigger refetch
 * @param {boolean} immediate - Whether to fetch immediately on mount
 * @returns {Object} { data, isLoading, error, refetch }
 */
const usePoll = (fetchFunction, interval = 5000, dependencies = [], immediate = true) => {
  const [data, setData] = useState(null);
  const [isLoading, setIsLoading] = useState(immediate);
  const [error, setError] = useState(null);
  const timerRef = useRef(null);
  const mountedRef = useRef(true);

  // Cleanup function to prevent state updates after unmount
  const safeSetState = useCallback((setter, value) => {
    if (mountedRef.current) {
      setter(value);
    }
  }, []);

  // Fetch function wrapped with loading and error handling
  const fetchData = useCallback(async () => {
    if (!fetchFunction) return;
    
    safeSetState(setIsLoading, true);
    safeSetState(setError, null);
    
    try {
      const result = await fetchFunction();
      safeSetState(setData, result);
    } catch (err) {
      safeSetState(setError, err);
      console.error('Error fetching data:', err);
    } finally {
      safeSetState(setIsLoading, false);
    }
  }, [fetchFunction, safeSetState]);

  // Function to manually trigger a fetch
  const refetch = useCallback(() => {
    fetchData();
  }, [fetchData]);

  // Set up polling interval
  useEffect(() => {
    if (immediate) {
      fetchData();
    }
    
    if (interval > 0) {
      timerRef.current = setInterval(fetchData, interval);
    }
    
    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
      mountedRef.current = false;
    };
  }, [interval, immediate, fetchData, ...dependencies]);

  return { data, isLoading, error, refetch };
};

export default usePoll;
