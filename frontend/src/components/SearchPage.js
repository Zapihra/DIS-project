import {api, currentUser} from "../api";
import TopBar from "./TopBar";
import PictureRow from "./PictureRow";
import { useState, useEffect, useRef } from "react";
import { Navigate, useParams } from "react-router-dom";


const SearchPage = () => {
    const user = currentUser();
    const {title} = useParams();
    const [pic, setPic] = useState([]);
    const [loading, setLoading] = useState(true);
    const effectDone = useRef(false)

    useEffect(() => {

        if (effectDone.current === false){
            
            const pictures = [];
            const private_id = [];
            const url = new URL(window.location.href)
            console.log(url)
            api.pictures(title,"").then(items => {console.log(items)});

            //get privated ids to a list
            api.getPrivate().then(items => {
                for (let i = 0; i < items.length; i++) {
                    const obj = items[i]
                    private_id.push(obj["picture_id"])
                }
            })

            // api.getHome().then( items => {
                
            //     //compare the privated list to the random list gotten
            //     const revied = [];
            //     for (let j = 0; j < items.length; j++) {
            //         if (!private_id.includes(items[j])){
            //                 revied.push(items[j])
            //             }
            //     }

            //     for (let i = 0; i < 20; i = i + 4) {
            //         pictures.push([revied[i], revied[i+1], revied[i+2], revied[i+3]])           
            // }
            // setPic(pictures);
            // setLoading(false);
            // })
            effectDone.current = true;
        }
        
    }, []);

    if (!user) return <Navigate to="/login"/>
    if (loading) return <div>Loading</div>

    return(
        <div>
            <TopBar/>
                
            {pic.map((index)=>(<PictureRow row={index}/>))}


        </div>
    )
}

export default SearchPage;