import { lazy, Suspense, useEffect } from "react";
import { Redirect, Route, Switch, useLocation } from "wouter";
import { Guarded } from "./parts/Guarded";
import { Loading } from "./parts/States";
import { Toaster } from "./parts/Toast";
import { SettingsProvider, useSettings } from "./settings/settings";
import { Page } from "./shell/Page";
import { isMissing, ProgramProvider, useProgram, without } from "./shell/program";
import { Shell } from "./shell/Shell";
import { WordProvider } from "./word/word";

/** Each section is a file of its own, loaded when it is first opened, and looks after the places below it. */
const Home = lazy(() => import("./pages/home"));
const Write = lazy(() => import("./pages/write"));
const Pieces = lazy(() => import("./pages/pieces"));
const Learn = lazy(() => import("./pages/learn"));
const Practice = lazy(() => import("./pages/practice"));
const Review = lazy(() => import("./pages/review"));
const Dictionary = lazy(() => import("./pages/dictionary"));
const Library = lazy(() => import("./pages/library"));
const Progress = lazy(() => import("./pages/progress"));
const Settings = lazy(() => import("./pages/settings"));
const Menu = lazy(() => import("./pages/menu"));
const Start = lazy(() => import("./pages/start"));

export function App() {
  const [place] = useLocation();
  return (
    <SettingsProvider>
      <ProgramProvider>
        <Toaster>
          <WordProvider>
            <FirstTime />
            <Shell>
              <Guarded place={place}>
                <Suspense fallback={<Page title={{ hi: "", en: "" }}><Loading /></Page>}>
                  <Switch>
                    <Route path="/" component={Home} />
                    <Route path="/write/*?" component={Write} />
                    <Route path="/pieces/*?" component={Pieces} />
                    <Route path="/learn/*?" component={Learn} />
                    <Route path="/practice/*?" component={Practice} />
                    <Route path="/review" component={Review} />
                    <Route path="/dictionary/*?" component={Dictionary} />
                    <Route path="/library/*?" component={Library} />
                    <Route path="/progress" component={Progress} />
                    <Route path="/settings/*?" component={Settings} />
                    <Route path="/menu" component={Menu} />
                    <Route path="/start/*?" component={Start} />
                    <Route><Redirect to="/" replace /></Route>
                  </Switch>
                </Suspense>
              </Guarded>
            </Shell>
          </WordProvider>
        </Toaster>
      </ProgramProvider>
    </SettingsProvider>
  );
}
/** Someone who opens the program for the first time chooses the language first; without the language data, they are told how to fetch it. */
function FirstTime() {
  const { settings, known } = useSettings();
  const missing = isMissing(useProgram().health);
  const [place, go] = useLocation();
  useEffect(() => {
    if (place !== "/" || !known) return;
    if (missing && !without.data) go("/start/data", { replace: true });
    else if (!settings.started) go("/start", { replace: true });
  }, [known, settings.started, missing, place, go]);
  return null;
}
