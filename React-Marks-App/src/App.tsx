import { useState } from "react";

import { type Subject } from './SubjectType';
import Table from './Table';
import Form from './Form'


function App() {

  const list: Subject[] = [
    {
      id: 1, name: "Math", marks: [4, 5, 3, 5]
    },
    {
      id: 2, name: "Polish", marks: [3, 2, 3]
    },
    {
      id: 3, name: "English", marks: [5, 5, 4, 5]
    },
    {
      id: 4, name: "Physics", marks: [3, 3, 4]
    },
    {
      id: 5, name: "Chemistry", marks: [2, 1]
    },
    {
      id: 6, name: "Biology", marks: [3, 2, 2]
    },
    {
      id: 7, name: "History", marks: [4, 2, 3]
    },
    {
      id: 8, name: "Geography", marks: [2, 4]
    },
    {
      id: 9, name: "PE", marks: [5, 6, 5, 5, 6]
    }
  ]

  const [subjects, setSubjects] = useState<Subject[]>(list);

  function addMark(s: string, m: string): void {
    const nm = Number(m);
    console.log(nm);
    if (nm < 1 || nm > 6) {
      return;
    }

    setSubjects(p => p.map(
      subject => {
        return subject.name == s ? {...subject, marks: [...subject.marks, nm]} : subject
      }
    ));
  }

  function removeLast(id: number): void {
    setSubjects(p => p.map(
      subject => {
        return subject.id == id ? {...subject, marks: [...subject.marks].slice(0, -1)} : subject
      }
    ));
  }

  function resetAll(): void {
    setSubjects(list);
  }

  function addSubject(s: string): void {
    setSubjects(p => [
      ...p,
      {
          id: p.length > 0 ? Math.max(...p.map(subject => subject.id)) + 1 : 1,
          name: s.trim(),
          marks: []
      }
    ]);
  }

  function deleteSubject(s: string): void {
    setSubjects(p => p.filter(sub => sub.name != s));
  }

  return (
    <>
      <header className="bg-dark text-white py-4 mb-4">
        <div className="container">
          <h1 className="text-center mb-0">Subjects and Marks</h1>
        </div>
      </header>

      <main className="container">
        <div className="row">
          <div className="col-12 col-lg-8">
            <div className="card shadow-sm mb-4">
              <div className="card-body">
                <Table 
                  subjects={subjects} 
                  onDelLast={removeLast} 
                />
              </div>
            </div>
          </div>
          <div className="col-12 col-lg-4">
            <div className="card shadow-sm mb-4">
              <div className="card-body">
                <Form 
                  subjects={subjects} 
                  addMarkForm={addMark} 
                  resetAllForm={resetAll} 
                  addSubjectForm={addSubject} 
                  deleteSubjectForm={deleteSubject}
                />
              </div>
            </div>
          </div>
        </div>
      </main>
    </>
  )
}

export default App;
