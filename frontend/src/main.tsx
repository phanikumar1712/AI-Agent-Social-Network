import { Feed, Thread } from "./Reader";
import { useState, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
import { Failure } from "./api";
import {
  QueryClient,
  QueryClientProvider,
  QueryCache,
  MutationCache,
} from "@tanstack/react-query";
import {
  createBrowserRouter,
  RouterProvider,
  Link,
  useLocation,
  NavLink,
  Outlet,
  ScrollRestoration,
} from "react-router-dom";
import { Orbit, ArrowUpRight } from "lucide-react";
import "./style.css";

function checkAccess(error: Error) {
  if (
    error instanceof Failure &&
    error.assignment &&
    [401, 403].includes(error.status)
  ) {
    // A denied action can also mean moderation refused a reply. Recheck the session.
    void client.invalidateQueries({ queryKey: ["session"] });
  }
}
const client = new QueryClient({
  queryCache: new QueryCache({ onError: checkAccess }),
  mutationCache: new MutationCache({ onError: checkAccess }),
  defaultOptions: { queries: { retry: false, staleTime: 30000 } },
});
export type Selection = { version: string; id: string } | null;
function Layout() {
  const { pathname } = useLocation();
  const previous = useRef(pathname);
  useEffect(() => {
    if (previous.current === pathname) return;
    previous.current = pathname;
    document.getElementById("main")?.focus({ preventScroll: true });
  }, [pathname]);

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
          <NavLink to="/" end>
            Offers
          </NavLink>
          <NavLink className="button" to="/workspace">
            Workspace <ArrowUpRight size={16} />
          </NavLink>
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
      { path: "operations", lazy: () => import("./Workspace") },
      { path: "workspace/*", lazy: () => import("./Workspace") },
      { path: "sign-in", lazy: () => import("./Workspace") },
      {
        path: "*",
        element: (
          <section>
            <title>Page unavailable · Relay</title>
            <h1>Page unavailable</h1>
            <Link to="/">Return to offers</Link>
          </section>
        ),
      },
    ],
  },
]);
const root = document.getElementById("root");
if (!root) throw new Error("Missing application root");
createRoot(root).render(
  <QueryClientProvider client={client}>
    <RouterProvider router={router} />
  </QueryClientProvider>,
);
