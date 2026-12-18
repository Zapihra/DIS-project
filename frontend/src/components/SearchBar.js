import { useState} from "react";
import {api} from '../api.js';

const SearchBar = () => {
    const [q, setQ] = useState("");
    const [by, setBy] = useState("title");

    const submit = (e) =>{
        e.preventDefault();
        api.pictures(q,by);
    };

    return (
    <form onSubmit={submit} className="searchBar">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search picture title"/>
        <button type="submit">Search</button>
    </form>)
    ;
};

export default SearchBar;