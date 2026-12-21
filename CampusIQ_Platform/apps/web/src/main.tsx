import React from "react";
import ReactDOM from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { httpBatchLink } from "@trpc/client";
import { trpc } from "./trpc";
import { supabase } from "./auth";
import App from "./App";
import "./styles.css";
import "./auth.css";

const queryClient = new QueryClient();
const trpcClient = trpc.createClient({
  links: [httpBatchLink({
    url: import.meta.env.VITE_API_URL || "/trpc",
    async headers() {
      const { data } = await supabase?.auth.getSession() ?? { data: { session: null } };
      return data.session ? { Authorization: `Bearer ${data.session.access_token}` } : {};
    },
  })],
});

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <trpc.Provider client={trpcClient} queryClient={queryClient}>
      <QueryClientProvider client={queryClient}>
        <App />
      </QueryClientProvider>
    </trpc.Provider>
  </React.StrictMode>,
);
