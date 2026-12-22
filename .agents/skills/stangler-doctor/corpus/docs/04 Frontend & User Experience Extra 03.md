Source: Zustand vs. Signals: Comparing React State Management Options - Kevin Schaffter, Better Programming
URL: https://betterprogramming.pub/zustand-vs-signals-e664bff2ce4a
Signals may be the future, but for now, here's why I'd prefer working with Zustand.
Kevin Schaffter — 13 min read, Dec 9, 2022
Over the years the React ecosystem has acquired a seemingly endless number of state management solutions. React developers now have a myriad of options beyond the once obvious and ubiquitous choice of Redux. MobX, Jotai, Recoil, Valtio, Zustand, Redux Toolkit, and Rematch are just a few of the available options to consider.
This leaves engineering teams with the difficult (and often contentious!) task of deciding how they want to manage state across their application.
We'll be comparing one of the most trendy state management libraries, zustand, along with Signals, a recent newcomer released by the Preact team.
Wait, but what about Context?
Ah yes, Context. The introduction of context API in React 16.3 created a bit of a stir in the react community. There was suddenly a way to manage state in your app without the need for a 3rd party library.
It was clean, flexible, intuitive and didn't add to bundle size, what's not to like? Unfortunately with the use of Context API came several now well-understood problems that require extra effort to solve. We'll go over the two primary issues of context dependencies and consumer re-rendering.
Despite Context never having been intended as a drop-in replacement for global state management, it has become a very popular solution nonetheless. We'll briefly touch upon these two Context issues to highlight what Zustand and Signals solve in their own unique fashion.
Context Dependency Issue
Due to the nature of data always flowing downwards in React, Context providers only have access to the contexts that are wrapped by. This illustrated in below diagram which should look very familiar to many:
```
export const App = () => {
  return (
    <LayoutProvider>
      <GraphQLProvider>
        <AuthProvider>
          <UserProvider>
            <ReliesOnUserProviderSoCannotBeMovedUpProvider>
              <GlobalSearchProvider>
                <NeedsAccessToAllProvidersAbove>
                  <YetAnotherProvider>
                    <Layout />
                  </YetAnotherProvider>
                </NeedsAccessToAllProvidersAbove>
              </GlobalSearchProvider>
            </ReliesOnUserProviderSoCannotBeMovedUpProvider>
          </UserProvider>
        </AuthProvider>
      </GraphQLProvider>
    </LayoutProvider>
  );
};
```
This becomes an issue when your context needs access to a piece of state lower down in the tree. Solutions to this issue may involve moving state higher to a shared ancestor or potentially storing state in a location that is globally accessible.
Context Consumer Re-rendering
Arguably the largest pitfall to using context for global state management is that all consumers of a given context will re-render whenever its context value changes.
This is often not desirable as components may only be concerned with a small portion of the state and not need to render when there has been no change.
To get around this you could create more contexts responsible for small pieces of state or wrap components in memo while only passing needed props to children. Unfortunately, both these options add complexity to your project and don't completely solve the root issue.
Comparing Zustand and Signals
Introduction to Signals
Signals were formally released in September 2022 and are now part of the Preact core library. A React package is also available for use in regular React projects.
Signals is a particularly interesting addition to the state management arena as the Preact team took a different approach from some of the more common flux (Redux / Rematch / Zustand) and atomic patterns (Recoil / Jotai).
Their primary goal was to create a solution as simple, intuitive and performant as possible. The API is reminiscent of Solid JS's state management solution via createSignal. Inspiration was also drawn from the following sources:
Vue: the .value getter
Svelte: For going always with assignments to track reactive updates
KnockoutJS + MobX: For the underlying principles of the reactivity system
Solid + S.js: For the signals name
Some proprietary reactive state management systems
In their words:
"Signals are reactive primitives for managing application state. What makes Signals unique is that state changes automatically update components and UI in the most efficient way possible. Automatic state binding and dependency tracking allows Signals to provide excellent ergonomics and productivity while eliminating the most common state management footguns. Signals are effective in applications of any size, with ergonomics that speed up the development of small apps, and performance characteristics that ensure apps of any size are fast by default."
Given how minimal and intuitive the signals API is, one can almost intuit how things work without reading much documentation or learning a new mental model.
They began with the desire to make the most simple and intuitive state update scenario shown below a reality.
```
// Imagine count is a variable that needs to be accessed through the app
const count = 0;

const Counter = () => {
  return (
   <button onClick={() => count++}>
      Value: {count.value}
    </button>
  );
}
```
With Signals:
```
const count = signal(0);

const Counter = () => {
  return (
   <button onClick={() => count.value++}>
      Value: {count.value}
    </button>
  );
}
```
A few important principles of signals:
Signals are referentially stable across renders (similar to refs in React)
Components can subscribe to values by accessing the .value property (no need for selectors)
If a signal's value hasn't changed, components and effects that use that signal's value won't be updated, even if the signal's dependencies have changed.
Dependencies across signals are automatically tracked (no dependency arrays)
Signals are able to update just the relevant updated portion of the DOM directly without re-rendering the whole component (In my opinion the most enticing feature of signals).
Introduction to Zustand
Zustand (which translates to state in German) was created by the same developer team that created Jotai ("state" in Japanese) and React Spring. Zustand has made quite a splash since its release in 2018, easily topping Recoil in downloads over the past two years.
Similar to Signals, Zustand kept developer experience front of mind and has a very simple and low boilerplate API. Those familiar with redux will feel very at home with Zustand as it follows Flux principles and has many design similarities.
In their words:
"A small, fast and scalable bearbones state-management solution using simplified flux principles. Has a comfy api based on hooks, isn't boilerplatey or opinionated."
A few important zustand principles:
Follows similar design patterns to Redux / Flux architecture
Uses hooks as a primary means of accessing data via selectors
Unopinionated / Flexible
Low boilerplate / simple API
Data is held within a single store (although it is possible to break this up)
What we are building
We will be building a simple to-do list in order to compare the libraries based on the following criteria:
Developer Experience
Performance
Developer Tooling
Developer Experience
Setup with signals:
Setting up signals is incredibly simple, just wrap a piece of state with signal() to make it reactive:
```
import { signal } from "@preact/signals-react";

export const lastUpdatedSignal = signal<string>("");
export const inputSignal = signal<string>("");
export const todosSignal = signal<{ text: string; completed: boolean }[]>([
  { text: "test", completed: false },
]);
```
Setup with Zustand
Zustand follows a similar pattern to Rematch and Redux Toolkit. You create your store that encompasses both the initial state and actions that modify it. Conventionally states and functions are colocated as seen below, however, it is also possible to define actions at a module level.
```
import { ChangeEvent } from "react";
import create from "zustand";

type Todo = { text: string; completed: boolean };

export type TodoState = {
  todos: Todo[];
  lastUpdated?: string;
  input: string;
  handleInput: (e: ChangeEvent<HTMLInputElement>) => void;
  addTodo: () => void;
  toggleIsCompleted: (index: number) => void;
  removeTodo: (index: number) => void;
};

export const useTodoStore = create<TodoState>((set) => ({
  todos: [{ text: "test", completed: false }],
  input: "",

  addTodo: () => {
    return set((state) => ({
      todos: [...state.todos, { text: state.input, completed: false }],
      input: "",
    }));
  },

  handleInput: (e: ChangeEvent<HTMLInputElement>) => {
    set({ input: e.target.value });
  },

  removeTodo: (index: number) => {
    set({
      todos: state.todos.filter((_, idx) => idx !== index),
    });
  },

  toggleIsCompleted: (index: number) => {
    set((state) => ({
      lastUpdated: new Date().toLocaleString(),
      todos: state.todos.map((todo, idx) => {
        if (idx === index) return { ...todo, completed: !todo.completed };
        return todo;
      }),
    }));
  },
}));
```
Reading/writing data with Signals
Reading and writing data with signals is extremely straightforward. To read and subscribe to the value of a signal just access the value property e.g. mySignal.value. Any subsequent updates to the value will re-render the component.
Writing to a signal only requires re-assignment to the value property. A good mental model for comparison would be react refs. Similar to refs, signals are also referentially stable across renders allowing them to be passed down safely to memoized components.
```
import { inputSignal, todosSignal, lastUpdatedSignal } from "./todo.signals";
import { InfoBar } from "./info-bar";
import { TodoList, TodoWrapper } from "../components";

const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
  inputSignal.value = e.target.value;
};

const handleAddTodo = () => {
  todosSignal.value = [
    ...todosSignal.value,
    { text: inputSignal.value, completed: false },
  ];
  inputSignal.value = "";
};

const handleTodoClick = (index: number) => () => {
  todosSignal.value = todosSignal.value.map((todo, idx) =>
    idx === index ? { ...todo, completed: !todo.completed } : todo
  );
  lastUpdatedSignal.value = new Date().toLocaleString();
};

const handleRemoveTodo = (index: number) => {
  todosSignal.value = todosSignal.value.filter((_, idx) => idx !== index);
};

export const Signals = () => {
  return (
    <TodoWrapper>
      <InfoBar />
      <TodoList
        inputValue={inputSignal.value}
        onAddTodo={handleAddTodo}
        onInputChange={handleInputChange}
        onTodoClick={handleTodoClick}
        todos={todosSignal.value}
        onRemoveTodo={handleRemoveTodo}
      />
    </TodoWrapper>
  );
};
```
While working with more complex nested data, it's important to note that the Preact team did not implement deep observability for signals. This means that it is always necessary to either replace the entire top level ".value" property or nest signals.
Deriving State
In the <InfoBar /> section portion of our todo app we want to access our signals to display the last updated time as well as the count of completed todos.
Because we do not want our component to re-render every time there is a modification to the todosSignal we can wrap it with the exported "computed" function.
This function will only trigger a re-render when the returned value differs (in our case a new count of completed todos) and also re-run any time a signal dependency inside the computed function changes.
```
import { memo } from "react";
import classes from "./InfoBar.module.scss";
import { lastUpdatedSignal, todosSignal } from "../todo.signals";
import { computed } from "@preact/signals-react";

export const InfoBar = memo(() => {
  const totalCompleted = computed(
    () => todosSignal.value.filter((t) => t.completed).length
  );

  return (
    <>
      <div className={classes.infoContainer}>
        <p>Total Completed:</p>
        <p>{totalCompleted.value}</p>
      </div>
      <div className={classes.infoContainer}>
        <p>Last Updated:</p>
        <p>{lastUpdatedSignal.value}</p>
      </div>
    </>
  );
});
```
Reading/writing data with Zustand
Reading and writing data in Zustand may look familiar to many due to the selector pattern in Redux with one major difference being that Zustand selectors encompass both state and actions.
Below we select all that is needed from our store to wire up our todo list. By default, Zustand does a strict equality check between old and new values.
```
// Only re-renders component if input !== previous input
const input = useTodoStore(state => state.input)
```
Because we are instead returning an object with our state and actions, and because objects are not referentially stable across renders, we need to pass Zustand's "shallow" utility function as a second argument to shallowly diff object properties. Our component will now re-render if any of the below values change.
```
import { TodoList, TodoWrapper } from "../components";
import { useTodoStore } from "./todoStore";
import shallow from "zustand/shallow";
import { InfoBar } from "./info-bar";

export const Zustand = () => {
  const { todos, handleInput, addTodo, toggleIsCompleted, input, removeTodo } =
    useTodoStore((state) => {
      return {
        removeTodo: state.removeTodo,
        input: state.input,
        lastUpdated: state.lastUpdated,
        todos: state.todos,
        handleInput: state.handleInput,
        addTodo: state.addTodo,
        toggleIsCompleted: state.toggleIsCompleted,
      };
    }, shallow);

  const handleTodoClick = (idx: number) => () => toggleIsCompleted(idx);

  return (
    <TodoWrapper>
      <InfoBar />
      <TodoList
        inputValue={input}
        onAddTodo={addTodo}
        onInputChange={handleInput}
        onTodoClick={handleTodoClick}
        todos={todos}
        onRemoveTodo={removeTodo}
      />
    </TodoWrapper>
  );
};
```
Writing data to a Zustand store requires using the "set" function which includes a callback with the previous state. Conveniently set automatically merges top-level state to avoid the need to spread on every update however more nested updates will still require the need to merge nested values. A getter function is also available within actions which can be called to retrieve pieces of state without updating data.
Deriving State
While accessing data in the below <InfoBar /> component we are shallowly diffing the returned values in the array. As a result this component will only re-render when the primitive values change (similarly accomplished via "computed" with signals).
```
import { memo } from "react";
import classes from "./InfoBar.module.scss";
import { useTodoStore } from "../todoStore";
import shallow from "zustand/shallow";

export const InfoBar = memo(() => {
  const [lastUpdated, totalCompleted] = useTodoStore(
    (state) => [
      state.lastUpdated,
      state.todos.filter((todo) => todo.completed).length,
    ],
    shallow
  );

  return (
    <>
      <div className={classes.infoContainer}>
        <p>Total Completed:</p>
        <p>{totalCompleted}</p>
      </div>
      <div className={classes.infoContainer}>
        <p>Last Updated:</p>
        <p>{lastUpdated}</p>
      </div>
    </>
  );
});
```
Performance
Performance with Signals
Both Zustand and Signals provide methods to prevent unnecessary re-renders for improved performance however Signals has several additional optimizations partly inspired by other reactive libraries.
For starters, let's look at the "computed" function a little closer. Any signal wrapped with "computed" will only run lazily when its ".value" property is accessed. This could prove helpful if the derived value is expensive and is only needed in certain conditions e.g. a child component being rendered after some user interaction.
Because dependencies within computed functions are also automagically tracked, the signal will only re-compute if any of those enclosed signals have been modified, otherwise returning the previously cached value. No need for dependency arrays!
Because computed values are themselves just signals, they can be used within other computed values. For an interesting read, you can check out how behind-the-scenes doubly linked lists are used to manage Signal dependencies and dependants.
```
// Cached by default
// Only recomputes when accessed or when todosSignal.value changes
const totalCompleted = computed(
  () => todosSignal.value.filter((t) => t.completed).length
);
```
Arguably one of the most differentiated performance features of signals is the ability to pass a signal value directly into JSX and have it rendered as text in the DOM without the need to re-render the containing component. This can have a tremendous performance benefit as any children of the component that is being updated will not re-render.
This means the less mental overhead of making sure all your props are referentially stable props and children memoized lower in the component tree.
```
const count = signal(0);

const Unoptimized = () => {
// Re-renders the component when `count` changes:
return <p>{count.value}</p>;
}

const Optimized = () => {
// Text automatically updates without re-rendering the component:
return <p>{count}</p>;
}
```
By skipping re-rendering the whole component it's possible to skip intermediary children re-rendering as illustrated below.
Performance with Zustand
Zustand provides several nice out-of-the-box optimizations. For one values from selectors are automatically checked for strict equality and bail out of a render if there is no change.
For arrays and objects that are returned from selectors, Zustand provides a convenient shallow diff comparison function that can be passed in as the second argument to your store hook. Alternatively, you can write your own comparison function for more fine-grained control.
```
const { todos, removeTodo } =
  useTodoStore((state) => {
    return {
      removeTodo: state.removeTodo,
      todos: state.todos,
    };
  },
  // Custom compare function
  (prevState, nextState) => myCompareFunction(prevState, nextState)
 );
```
One slight disadvantage I noticed while comparing deriving state in Signals with computed values compared with using Selectors in Zustand, is that Zustand selectors always run on store updates and only prevent re-renders after doing a diff comparison.
With the nature of Signal values being more modular, computed functions may run less often on dependency changes. This means that expensive selector functions in Zustand might be called unnecessarily only to later determine that both the new and previous returned values are the same. It is certainly possible to have smaller Zustand stores to prevent this issue but that may pose new challenges. In real-world terms this is probably not an issue for most.
Signals
```
// Only runs if todosSignal Changes
const totalCompleted = computed(
  () => todosSignal.value.filter((t) => t.completed).length
);
```
Zustand
```
// Runs every time the store changes
// Only updates if returned values don't pass strict equality check
  const [lastUpdated, totalCompleted] = useTodoStore(
    (state) => [
      state.lastUpdated,
      state.todos.filter((todo) => todo.completed).length,
    ],
    shallow
  );
```
Developer Tooling
Zustand has built quite a following relative to its peers and as a result, has built a rich ecosystem of third-party add-on libraries. Local storage persists, form helper add-ons, MobX API adaptors, and many more. Zustand also provides easy integration to redux devtools to provide observability across your application.
Signals, being a relatively newcomer to the state management world does not share the same robust eco-system but that may change as time progresses.
Based on the npm trend download history, the future looks bright for Zustand, and in a world where libraries come and go, it's important to think critically about which horse to place your bets on.
It is also important to note that at the time of writing this article signals do not support concurrent mode in React however there has been some mention of adding a "concurrent mode safe" in the future.
Closing Thoughts
Signals is certainly an exciting addition to the react state management roster and I look forward to seeing it gather steam in the coming years. Devtooling for signals would be a very nice addition however it is fully possible this functionality could be added in the future. It's important to note that signals are still very new and haven't yet been battle tested to the same extent as Zustand.
For the time being, I think I would personally still reach for Zustand over Signals in a large production application for several reasons. One is that Flux and Redux patterns (which Zustand was inspired by) are at this point well understood and easy to pick up on. With Signal's lack of deep reactivity of nested data, more time and thought may need to be applied to structuring data.
It's also important to note that the React signals package uses internal react APIs, including the hilariously named __SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED. This may give some pause as these internal APIs may not be stable over time. That being said, the developer ergonomics of Signals and the ability to swap out text in the DOM directly on state changes is quite enticing.