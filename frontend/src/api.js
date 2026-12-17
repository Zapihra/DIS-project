//Functions are clled from this file
//backend address
const API = "http://localhost:8000";

// for mongo images need one too here

//User picked on the login page
export function currentUser(){
    return JSON.parse(localStorage.getItem("user"));
}

//sends request to backend and JSON body if there is any and reads the JSON answer
async function request(method, path, body){
    const res = await fetch(API + path, {
        method, 
        headers: body ? {"Content-Type": "application/json"}: undefined,
        body: body ? JSON.stringify(body) : undefined,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Request failed");
    return data;
}

//One function per end point and all URLs are in one place so if anything need changing can be changed here
//https://medium.com/@wolfflucas/the-definitive-guide-to-make-api-calls-in-react-4c4da98f4d1c
export const api = {
    pictures: (q,by,role) => request("GET", `/pictures?q=${encodeURIComponent(q)}&by=${by}&role=${role}`),
    picture: (id, role) => request("GET", `/pictures/${id}?role=${role}`),
    comments: (id, role) => request("GET", `/pictures/${id}/comments?role=${role}`),
    addComment: (id, user_id, text) => request("POST", `/pictures/${id}/comments`,{user_id, text}),
    users: (q) => request("GET", `/admin/users?q=${encodeURIComponent(q)}`),
    setCanComment: (id,value) => request("PATCH", `/admin/users/${id}/can_comment`,{value}),
    setBanned: (id,value) => request("PATCH", `/admin/users/${id}/banned`,{value}),
    setPrivate: (id,value) => request("PATCH", `/admin/pictures/${id}/private`,{value}),
    deleteComment: (commentId, userId) => request("DELETE", `/comments/${commentId}?user_id=${userId}`),
    getHome: () => request("GET", `/picture/getHome`),
    userInfo: (userId) => request("GET", `/user/${userId}/login`),
    getPrivate: () => request("GET", `/private`)
}



