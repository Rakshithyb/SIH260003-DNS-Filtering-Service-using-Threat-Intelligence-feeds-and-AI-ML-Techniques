import { useState, useEffect, useRef } from 'react';
import { queriesApi } from '../services/api';
import type { DNSQuery } from '../types';

export function useLiveFeed(pollingIntervalMs = 5000) {
  const [queries, setQueries] = useState<DNSQuery[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const [isPaused, setIsPaused] = useState<boolean>(false);
  const isPausedRef = useRef(isPaused);
  
  const isMounted = useRef(true);
  const wsRef = useRef<WebSocket | null>(null);

  // Keep ref in sync
  useEffect(() => {
    isPausedRef.current = isPaused;
  }, [isPaused]);

  // Initial fetch for historical data
  useEffect(() => {
    isMounted.current = true;
    
    const fetchInitial = async () => {
      try {
        const data = await queriesApi.getRecent(50);
        if (isMounted.current) {
          setQueries(data);
          setLoading(false);
        }
      } catch (err: any) {
        if (isMounted.current) {
          setError(err.message || 'Failed to fetch live feed');
          setLoading(false);
        }
      }
    };
    
    fetchInitial();

    return () => {
      isMounted.current = false;
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  // WebSocket / Polling logic
  useEffect(() => {
    let timeoutId: any;
    let isPolling = false;

    const setupWebSocket = () => {
      // Connect to WebSocket
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const wsUrl = baseUrl.replace(/^http/, 'ws') + '/ws';
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onmessage = (event) => {
        if (!isMounted.current || isPausedRef.current) return;
        
        try {
          const newQuery = JSON.parse(event.data);
          setQueries(prev => {
            const updated = [newQuery, ...prev].slice(0, 50);
            return updated;
          });
        } catch (e) {
          console.error("Failed to parse WS message", e);
        }
      };

      ws.onerror = (e) => {
        console.error("WebSocket error", e);
        // Fallback to polling
        if (!isPolling) {
          isPolling = true;
          startPolling();
        }
      };

      ws.onclose = () => {
        console.log("WebSocket closed");
        wsRef.current = null;
        if (isMounted.current && !isPolling) {
          isPolling = true;
          startPolling();
        }
      };
    };

    const startPolling = async () => {
      if (!isMounted.current) return;
      
      if (!isPausedRef.current) {
        try {
          const data = await queriesApi.getRecent(50);
          if (isMounted.current) {
            setQueries(data);
            setError(null);
          }
        } catch (err: any) {
          if (isMounted.current) {
            setError(err.message || 'Failed to fetch live feed');
          }
        }
      }
      
      if (isMounted.current) {
        timeoutId = setTimeout(startPolling, pollingIntervalMs);
      }
    };

    setupWebSocket();
    
    return () => {
      clearTimeout(timeoutId);
    };
  }, [pollingIntervalMs]);

  return { queries, loading, error, isPaused, setIsPaused };
}
