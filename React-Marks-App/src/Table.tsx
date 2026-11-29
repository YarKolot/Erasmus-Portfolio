import { type Subject} from './SubjectType';

type TableProps = {
    subjects: Subject[];
    onDelLast: (id: number) => void;
};

function Table(props: TableProps) {
    const subjects = props.subjects;
    const onDelLast = props.onDelLast;

    const avg = (marks: number[]) => {
        if (marks.length === 0) return 0;

        return marks.reduce((sum, mark) => sum + mark, 0) / marks.length;
    };

    return (
        <div className="card shadow-sm">
            <div className="card-body">
                <h5 className="card-title mb-3">List of Subjects and Marks</h5>

                <div className="table-responsive">
                    <table className="table table-striped table-hover table-bordered align-middle mb-0 text-center align-middle">

                        <thead className="table-dark">
                            <tr>
                                <th scope="col">ID</th>
                                <th scope="col">Subject</th>
                                <th scope="col">Marks</th>
                                <th scope="col">Average</th>
                                <th scope="col">Delete</th>
                            </tr>
                        </thead>

                        <tbody>
                            {subjects.map((sub) => {
                                const average = avg(sub.marks);

                                return (
                                    <tr key={sub.id}>
                                        <td>{sub.id}</td>

                                        <td className="fw-semibold">
                                            {sub.name}
                                        </td>

                                        <td>
                                            {sub.marks.length > 0
                                                ? sub.marks.join(', ')
                                                : <span className="text-secondary">None</span>
                                            }
                                        </td>

                                        <td>
                                            {sub.marks.length > 0 ? (
                                                <span className={`badge ${
                                                    average >= 5
                                                        ? 'text-bg-success'
                                                        : average >= 2
                                                            ? 'text-bg-warning'
                                                            : 'text-bg-danger'
                                                }`}>
                                                    {average.toFixed(2)}
                                                </span>
                                            ) : (
                                                <span className="text-secondary">None</span>
                                            )}
                                        </td>

                                        <td>
                                            <button
                                                type="button"
                                                className="btn btn-sm btn-outline-danger"
                                                onClick={() => onDelLast(sub.id)}
                                                disabled={sub.marks.length === 0}
                                            >
                                                Remove last
                                            </button>
                                        </td>
                                    </tr>
                                );
                            })}

                            {subjects.length === 0 && (
                                <tr>
                                    <td colSpan={5} className="text-center text-secondary py-4">
                                        No subjects
                                    </td>
                                </tr>
                            )}
                        </tbody>

                    </table>
                </div>
            </div>
        </div>
    );
}

export default Table;
