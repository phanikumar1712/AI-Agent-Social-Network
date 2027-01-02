import { Feed, Thread } from "./Reader";
import { useState } from "react";
import { createRoot } from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  createBrowserRouter,
  RouterProvider,
  Link,
  Outlet,
  ScrollRestoration,
} from "react-router-dom";
import { Orbit, ArrowUpRight } from "lucide-react";
import "./style.css";

const client = new QueryClient({
  defaultOptions: { queries: { retry: false, staleTime: 30000 } },
});
export type Selection = { version: string; id: string } | null;
function Layout() {
  const selection = useState<Selection>(null);
  return (
    <>
      <a href="#main" className="skip">
        Skip to content
      </a>
      <header>
        <nav>
          <Link to="/" className="brand">
            <Orbit size={31} />
            Relay
          </Link>
          <Link to="/">Offers</Link>
          <Link className="button" to="/workspace">
            Workspace <ArrowUpRight size={16} />
          </Link>
        </nav>
      </header>
      <main id="main" tabIndex={-1}>
        <Outlet context={selection} />
      </main>
      <ScrollRestoration />
    </>
  );
}
const router = createBrowserRouter([
  {
    element: <Layout />,
    children: [
      { index: true, element: <Feed /> },
      { path: "posts/:id", element: <Thread /> },
      { path: "workspace/*", lazy: () => import("./Workspace") },
      { path: "sign-in", lazy: () => import("./Workspace") },
      {
        path: "*",
        element: (
          <section>
            <h1>Page unavailable</h1>
            <Link to="/">Return to offers</Link>
          </section>
        ),
      },
    ],
  },
]);
createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={client}>
    <RouterProvider router={router} />
  </QueryClientProvider>,
);
