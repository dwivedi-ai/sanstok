import { Redirect, Route, Switch } from "wouter";
import { CollectionPage, Library } from "./Browse";
import { COLLECTIONS } from "./collections";
import { FalseFriendPage, FaultPage, FigurePage } from "./Craft";
import { ExercisePage } from "./Exercise";
import { IdiomPage, MaximPage, SayingPage } from "./Line";
import { PassagePage, WordsPage } from "./Passage";
import { PatternPage } from "./Pattern";
import { Rule } from "./Rule";

export default function LibrarySection() {
  return (
    <Switch>
      <Route path="/library" component={Library} />
      {COLLECTIONS.map(c => <Route key={c.key} path={`/library/${c.key}`}><CollectionPage key={c.key} of={c} /></Route>)}
      <Route path="/library/passages/:id/words">{({ id }) => <WordsPage id={id} />}</Route>
      <Route path="/library/passages/:id/exercise">{({ id }) => <ExercisePage id={id} />}</Route>
      <Route path="/library/passages/:id">{({ id }) => <PassagePage id={id} />}</Route>
      <Route path="/library/sayings/:id">{({ id }) => <SayingPage id={id} />}</Route>
      <Route path="/library/patterns/:id">{({ id }) => <PatternPage id={id} />}</Route>
      <Route path="/library/rules/:id">{({ id }) => <Rule id={id} />}</Route>
      <Route path="/library/idioms/:id">{({ id }) => <IdiomPage id={id} />}</Route>
      <Route path="/library/maxims/:id">{({ id }) => <MaximPage id={id} />}</Route>
      <Route path="/library/figures/:id">{({ id }) => <FigurePage id={id} />}</Route>
      <Route path="/library/faults/:id">{({ id }) => <FaultPage id={id} />}</Route>
      <Route path="/library/false-friends/:id">{({ id }) => <FalseFriendPage id={id} />}</Route>
      <Route><Redirect to="/library" replace /></Route>
    </Switch>
  );
}
