import { Redirect, Route, Switch } from "wouter";
import { DetailsPage } from "./Details";
import { List } from "./List";
import { New } from "./New";
import { PreservePage } from "./Preserve";
import { Trash } from "./Trash";
import { VersionsPage } from "./Versions";

export default function Pieces() {
  return (
    <Switch>
      <Route path="/pieces" component={List} />
      <Route path="/pieces/new" component={New} />
      <Route path="/pieces/trash" component={Trash} />
      <Route path="/pieces/:id">{({ id }) => <DetailsPage key={id} id={id} tab="details" />}</Route>
      <Route path="/pieces/:id/words">{({ id }) => <DetailsPage key={id} id={id} tab="words" />}</Route>
      <Route path="/pieces/:id/versions">{({ id }) => <VersionsPage key={id} id={id} />}</Route>
      <Route path="/pieces/:id/preserve">{({ id }) => <PreservePage key={id} id={id} />}</Route>
      <Route><Redirect to="/pieces" replace /></Route>
    </Switch>
  );
}
