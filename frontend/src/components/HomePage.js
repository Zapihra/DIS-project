//home page -> can see pictures and click them -> takes to the picture page
//in admin -> can take to admin view
import TopBar from "./TopBar";
import PictureRow from "./PictureRow";
import { Navigate } from "react-router-dom";
import { useState, useEffect, useRef } from "react";

import {api, currentUser} from "../api";

const HomePage = () => {
    const user = currentUser();
    const [pic, setPic] = useState([]);
    const [loading, setLoading] = useState(true);
    const effectDone = useRef(false)
    //const navigate = useNavigate();

    useEffect(() => {

        //going through fetching of pictures once
        if (effectDone.current === false){
            const pictures = [];
            const private_id = [];
            //get privated ids to a list
            api.getPrivate().then(items => {
                for (let i = 0; i < items.length; i++) {
                    const obj = items[i]
                    private_id.push(obj["picture_id"])
                }
            }).catch((e)=> setError(e.message))

            api.getHome().then( items => {
                
                //compare the privated list to the random list gotten
                const revied = [];
                for (let j = 0; j < items.length; j++) {
                    if (!private_id.includes(items[j])){
                            revied.push(items[j])
                        }
                }
                //using list of four to give it to picture row
                for (let i = 0; i < 20; i = i + 4) {
                    pictures.push([revied[i], revied[i+1], revied[i+2], revied[i+3]])           
            }
            setPic(pictures);
            setLoading(false);
            }).catch((e)=> setError(e.message));
            effectDone.current = true;
        }
        
    }, []);

    //checking if user is logged in if not redirected
    if (!user) return <Navigate to="/login"/>
    if (loading) return <div>Loading</div>

    return(
        <div>
            <TopBar/>
                
            {pic.map((index)=>(<PictureRow row={index}/>))}


        </div>
    )
}

export default HomePage;