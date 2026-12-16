// admin view -> has user search and picture search
// admin can ban and block users
//This page is only for the admin
import { useState, useEffect } from "react";
import { Navigate,useNavigate } from "react-router-dom";
import {api, currentUser} from "../api";
import PictureSearch from "./PictureSearch";
import TopBar from "./TopBar";

const AdminPage = () => {
    const navigate = useNavigate();
    const user = currentUser();
    const [userQuery, setUserQuery] = useState("");
    const[users, setUsers] = useState([]);
    const[pictures, setPictures] = useState([]);
    const [error, setError] = useState("");

    // When the page opens all users and pictures are loaded 
    useEffect(()=>{
        if(user && user.role === "admin"){
            api.users("").then(setUsers).catch((e)=> setError(e.message))
            api.pictures("","title","admin").then(setPictures).catch((e)=> setError(e.message))
        }
    }, []
    );

    if (!user) return <Navigate to="/login"/>
    if (user.role !== "admin") return <Navigate to="/home"/>

    // Search users
    const searchUsers = (e) =>{
        e.preventDefault();
        api.users(userQuery).then(setUsers).catch((e)=> setError(e.message));
    };

    //Search pictures
    const searchPictures = (q,by) =>{
        api.pictures(q,by, "admin").then(setPictures).catch((e) => setError(e.message))
    }

    //change can_comment and is_banned status and after backend returns ok then the row in list is updated and shown
    const toggleUser = (u, field, apiCall)=>{
        apiCall(u.user_id, !u[field]).then(()=> setUsers(users.map((x) => x.user_id == u.user_id ? { ...x, [field] : !u[field]}:x))).catch((e)=> setError(e.message));
    };

    //make picture pirvate or public and update that row
    const togglePrivate = (p) =>{
        api.setPrivate(p.picture_id, !p.is_private).then(()=> setPictures(pictures.map((x) => x.picture_id === p.picture_id ? {...x, is_private : !p.is_private}: x))).catch((e)=> setError(e.message));
    };


    return(
        <>
        <div className="page">
            <TopBar/>
            <h2>Admin</h2>
            {error && <p className="error">{error}</p>}

            <h3>Users</h3>
            <form onSubmit={searchUsers}>
                <input value={userQuery} onChange={(e) => setUserQuery(e.target.value)} placeholder="Search users"/>
                <button type="submit">Search</button>
            </form>
            <ul className="list">
                {users.map((u)=>(
                    <li key={u.user_id}>
                        <strong>{u.display_name}</strong><span className="muted">({u.role})</span>
                        {!u.can_comment && <span className="private">comments blocked</span>}
                        {u.is_banned && <span className="private">banned</span>}
                        {u.role !== "admin" && (
                            <span style={{ float: "right"}}>
                                <button onClick={() => toggleUser(u,"can_comment", api.setCanComment)}>
                                    {u.can_comment ? "Block comments" : "Allow comments"}
                                </button>
                                <button onClick={() => toggleUser(u, "is_banned", api.setBanned)}>
                                    {u.is_banned ? "Unban" : "Ban"}
                                </button>
                            </span>
                        )}
                    </li>
                ))}
            </ul>
            <h3>Pictures</h3>
            <PictureSearch onSearch={searchPictures}/>
            <ul className="list">
                {pictures.map((p) =>(
                    <li key={p.picture_id}>
                        <span className="clickable" onClick={() => navigate (`/watcher/${p.owner}/${p.picture_id}`)}>
                            <strong>{p.title}</strong>
                        </span>
                        <span className="muted"> by {p.owner}
                        </span>
                        {p.is_private && <span className="private">(private)</span>}
                        <button style={{float: "right"}} onClick={()=> togglePrivate(p)}>
                            {p.is_private ? "Make public" : "Make private"}
                        </button>
                    </li>
                ))}

            </ul>
        </div>
        </>
    );
};

export default AdminPage;