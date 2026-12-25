import { Route, Switch } from "wouter";
import { Data } from "./Data";
import { Language } from "./Language";
import { Level } from "./Level";
import { Where } from "./Where";

/** The first start: the language, then lesson 1 or the placement check. `/start/data` says what to do when the language data is not there. */
export default function Start() {
  return (
    <Switch>
      <Route path="/start/where" component={Where} />
      <Route path="/start/level" component={Level} />
      <Route path="/start/data" component={Data} />
      <Route component={Language} />
    </Switch>
  );
}
