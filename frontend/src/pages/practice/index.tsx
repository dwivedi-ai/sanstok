import { Route, Switch } from "wouter";
import { Drill } from "./Drill";
import { Topics } from "./Topics";

export default function Practice() {
  return (
    <Switch>
      <Route path="/practice/:skill">{({ skill }) => <Drill key={skill} skill={decodeURIComponent(skill)} />}</Route>
      <Route><Topics /></Route>
    </Switch>
  );
}
