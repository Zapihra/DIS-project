//Helper for searching pictures form admin page and home page
//Search by tag and title

import { useState} from "react";

const PictureSearch = ({ onSearch}) => {
    const [q, setQ] = useState("");
    const [by, setBy] = useState("title");

    const submit = (e) =>{
        e.preventDefault();
        onSearch(q, by);
    };

    return (
    <form onSubmit={submit}>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search pictures"/>
        <select value={by} on onChange={(e) => setBy(e.target.value)}>
            <option value="title">Title</option>
            <option value="tag">Tag</option>
        </select>
        <button type="submit">Search</button>
        <button type="button" onClick={()=>{ setQ(""); onSearch("", by);}}>Show all</button>
    </form>)
    ;
};

export default PictureSearch;
