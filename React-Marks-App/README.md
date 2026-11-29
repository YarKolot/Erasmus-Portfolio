# React Marks App — School Grades Tracker

A small single-page app for tracking school subjects and their marks, built with **React 19 + TypeScript + Vite** and styled with **Bootstrap 5**. The UI is in Polish. Created as a learning exercise for React state management and component composition.

## Overview

- Add marks (1–6) to a subject and see the average update instantly.
- Add new subjects and delete existing ones.
- Remove the last mark of a subject or reset everything back to the initial dataset.
- Averages are color-coded (green ≥ 5, yellow ≥ 2, red below) as Bootstrap badges.

## Tech Stack

- **React 19** with the React Compiler (`babel-plugin-react-compiler`)
- **TypeScript** (~6.0)
- **Vite 8** (`@vitejs/plugin-react`)
- **Bootstrap 5** for styling
- **Oxlint** for linting

## Architecture

```
React-Marks-App/
├── index.html
├── src/
│   ├── main.tsx          # entry point, imports Bootstrap CSS
│   ├── App.tsx           # state (subjects) + all handlers
│   ├── Table.tsx         # subjects/marks table with averages
│   ├── Form.tsx          # add-mark / add-subject / delete-subject forms
│   └── SubjectType.tsx   # shared Subject type
├── vite.config.ts
└── package.json
```

State lives in `App.tsx` as a `Subject[]` (`{ id, name, marks }`) and is passed down to `Table` and `Form` along with handler callbacks.

## Features

- List of subjects with id, name, marks and computed average.
- Add a mark to a selected subject (validated to the 1–6 range).
- Add a new subject (auto-assigned id).
- Delete a subject by name.
- Remove the last mark of a subject.
- Reset all changes to the initial data.
- Responsive two-column layout (table + forms) via Bootstrap grid.

## Running Locally

```bash
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/React-Marks-App
npm install
npm run dev
```

Then open the local URL printed by Vite.

Other scripts:

```bash
npm run build    # type-check and production build
npm run preview  # preview the production build
npm run lint     # run Oxlint
```