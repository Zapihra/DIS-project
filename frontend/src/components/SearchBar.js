import { useState} from "react";
import {api} from '../api.js';
import {useNavigate} from 'react-router-dom';

const SearchBar = () => {
    const [q, setQ] = useState("");
    const [by, setBy] = useState("title");
    const navigate = useNavigate();

    const submit = (e) =>{
        e.preventDefault();
        navigate(`/search/${q}`);
        window.location.reload();
    };

    return (
    <form onSubmit={submit} className="searchBar">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search picture title"/>
        <button type="submit">Search</button>
    </form>)
    ;
};

export default SearchBar;