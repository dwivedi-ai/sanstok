import { Route, Switch } from "wouter";
import { Keys } from "./Keys";
import { Preferences } from "./Preferences";
import { Sources } from "./Sources";

export default function Settings() {
  return (
    <Switch>
      <Route path="/settings/keys" component={Keys} />
      <Route path="/settings/sources" component={Sources} />
      <Route component={Preferences} />
    </Switch>
  );
}
