import { Route, Switch } from "wouter";
import { Course } from "./Course";
import { Lesson } from "./Lesson";

export default function Learn() {
  return (
    <Switch>
      <Route path="/learn/:lesson">{({ lesson }) => <Lesson key={lesson} id={lesson} />}</Route>
      <Route><Course /></Route>
    </Switch>
  );
}
