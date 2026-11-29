import { type Subject } from './SubjectType';
import React, { useState } from "react";

type FormProps = {
    subjects: Subject[],
    addMarkForm: (s: string, m: string) => void,
    resetAllForm: () => void,
    addSubjectForm: (s: string) => void,
    deleteSubjectForm: (s: string) => void
}

function Form(props: FormProps) {
    const subjects = props.subjects;
    const addMarkForm = props.addMarkForm;
    const resetAllForm = props.resetAllForm;
    const addSubjectForm = props.addSubjectForm;
    const deleteSubjectForm = props.deleteSubjectForm;

    const [markInput, setMarkInput] = useState('');
    const [subjectSelect, setSubjectSelect] = useState("Math");

    const [subjectInput, setSubjectInput] = useState("");

    const [subjectDeleteSelect, setSubjectDeleteSelect] = useState("Math");

    const handleSubmit = (event: React.SyntheticEvent<HTMLFormElement>) => {
        event.preventDefault();
        const s = subjectSelect;
        const m = markInput;
        addMarkForm(s, m);

        setMarkInput(m);
        setSubjectSelect(s);
    };

    const handleAddSubject = (event: React.SyntheticEvent<HTMLFormElement>) => {
        event.preventDefault();
        const s = subjectInput;

        addSubjectForm(s);

        setSubjectInput(s)
    }

    const handleDeleteSubject = (event: React.SyntheticEvent<HTMLFormElement>) => {
        event.preventDefault();
        const s = subjectDeleteSelect;

        deleteSubjectForm(s);

        setSubjectInput("Math");
    }

    
return (
    <div className="d-flex flex-column gap-3">
        
        <div className="card shadow-sm">
            <div className="card-body">
                <h5 className="card-title mb-3">Add a Mark</h5>

                <form onSubmit={handleSubmit} onReset={resetAllForm}>
                    <div className="row">
                        <div className="col">
                            <div className="mb-3">
                                <label className="form-label" htmlFor="subject-mark">
                                    Subject
                                </label>

                                <select
                                    className="form-select"
                                    id="subject-mark"
                                    value={subjectSelect}
                                    onChange={(e) => setSubjectSelect(e.target.value)}
                                >
                                    {subjects.map(subject => (
                                        <option key={subject.id} value={subject.name}>
                                            {subject.name}
                                        </option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        <div className="col">
                            <div className="mb-3">
                                <label htmlFor="mark" className="form-label">
                                    Mark
                                </label>

                                <input
                                    className="form-control"
                                    id="mark"
                                    type="number"
                                    value={markInput}
                                    onChange={(e) => setMarkInput(e.target.value)}
                                    placeholder="M"
                                    min="1"
                                    max="6"
                                    required
                                />
                            </div>
                        </div>
                    </div>

                    <div className="d-flex gap-2">
                        <button type="submit" className="btn btn-dark flex-grow-1">
                            Add
                        </button>

                        <button type="reset" className="btn btn-outline-secondary">
                            Reset changes
                        </button>
                    </div>
                </form>
            </div>
        </div>

        <div className="card shadow-sm">
            <div className="card-body">
                <h5 className="card-title mb-3">Add a Subject</h5>

                <form onSubmit={handleAddSubject}>
                    <div className="mb-3">
                        <label htmlFor="new-subject" className="form-label">
                            Subject name
                        </label>
                        
                        <div className="row">
                            <div className="col">
                                <input
                                    className="form-control"
                                    id="new-subject"
                                    type="text"
                                    value={subjectInput}
                                    onChange={(e) => setSubjectInput(e.target.value)}
                                    placeholder="New subject"
                                    required
                                />
                            </div>
                            <div className="col">
                                <button type="submit" className="btn btn-success w-100">
                                    Add
                                </button>
                            </div>
                        </div>
                    </div>
                </form>
            </div>
        </div>

        <div className="card shadow-sm">
            <div className="card-body">
                <h5 className="card-title mb-3">Delete a Subject</h5>

                <form onSubmit={handleDeleteSubject}>
                    <div className="mb-3">
                        <label htmlFor="delete-subject" className="form-label">
                            Select a subject
                        </label>
                        
                        <div className="row">
                            <div className="col">
                                <select
                                    className="form-select"
                                    id="delete-subject"
                                    value={subjectDeleteSelect}
                                    onChange={(e) => setSubjectDeleteSelect(e.target.value)}
                                >
                                    {subjects.map(subject => (
                                        <option key={subject.id} value={subject.name}>
                                            {subject.name}
                                        </option>
                                    ))}
                                </select>
                            </div>
                            <div className="col">
                                <button type="submit" className="btn btn-danger w-100">
                                    Delete
                                </button>
                            </div>
                        </div>
                    </div>
                </form>
            </div>
        </div>

    </div>
);

}

export default Form;