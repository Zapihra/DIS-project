//handles the addition, deletion and showing of comments
//Show comments for all users but only watcehr and content maker can add more comments
//Admin can delte all comments, watcehr can only delete their own comments and content maker can delete comments unser their own video but not other
//Rights are cheked for the right for commenting and deleting


import {useEffect, useState} from "react"
import {api, currentUser} from "../api"

const Comment = ({pictureId, ownerId}) =>{

    const user = currentUser();
    const [comments, setComments] = useState([]);
    const [text, setText] = useState("")
    const [error,setError] = useState("");

    //load comments from postgre
    const load =()=>{
        api.comments(pictureId, user.role).then(setComments).catch((e) => setError(e.message));
    };

    //load when the component appears or the picture changes
    useEffect(load, [pictureId]);

    //Send new comment and reload the comment list
    const submit = (e) =>{
        e.preventDefault();
        if (text.trim() === "") return;
        api.addComment(pictureId, user.user_id, text).then(()=>{setText(""); setError(""); load();}).catch((e) => setError(e.message));
    };

    // check who can delete comment
    const canDelete = (c) =>user.role === "admin" || c.user_id === user.user_id || ownerId === user.user_id;

    //Delete comment and reload comment list
    const remove = (commentId) => {
        if (!window.confirm("Delete this comment?")) 
            return;
        api.deleteComment(commentId, user.user_id).then(()=> {setError(""); load();}).catch((e) => setError(e.message));
    };

    // admins can't comment do no need to show them form
    //Show comments newest first
    return (
        <div className="comment">
            <h3> Comments ({comments.length})</h3>
            {user.role !== "admin" && (
                <form onSubmit={submit}>
                    <input value={text} onChange={(e) => setText(e.target.value)} placeholder="Write a comment" style={{width: "70%"}} />
                    <button type="submit">Send</button>
                </form>
            )}
            {error && <p className="error">{error}</p>}
            <ul className="list">
                {comments.slice().reverse().map((c)=>(
                    <li key={c.comment_id} className={c.is_hidden ? "hidden-comment" : ""}>
                        <strong>{c.author}</strong>: {c.comment}
                        {c.is_hidden && <span className="muted"> (hidden)</span>}
                        {canDelete(c)&& (<button className="link-button" style={{float: "right"}} onClick={()=> remove(c.comment_id)}>Delete</button>)}
                    </li>
                ))}

            </ul>
        </div>

    );
};

export default Comment;