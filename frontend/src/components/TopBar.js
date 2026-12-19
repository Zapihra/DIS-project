//Help navigate between pages. Shows who is logged in and based on role shows different options for user

import { Link, useNavigate } from "react-router-dom";
import { currentUser } from "../api";
import './css/topBar.css';
import SearchBar from "./SearchBar";

const TopBar = () =>{
    const navigate =useNavigate();
    const user = currentUser();

    //Froget user and navigate back to login page
    const logout = () =>{
        localStorage.removeItem("user");
        navigate("/login")
    };

    return (
        <div className="topbar">
            <Link to= "/home" className="link" reloadDocument>home</Link>
            {user?.role === "admin" && <Link to="/admin" className="link">Admin</Link>}
            <SearchBar/>
            <span className="muted">{user?.display_name} ({user?.role})</span>
            <button onClick={logout} className="switchButton">Switch users</button>
        </div>
    );
};

export default TopBar;