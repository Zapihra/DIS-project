import './App.css';

import AdminPage from './components/AdminPage';
import HomePage from './components/HomePage';
import WatcherPage from './components/WatcherPage';
import LoginPage from './components/LoginPage';
import WrongPage from './components/WrongPage';
import SearchPage from './components/SearchPage';
import 'bootstrap/dist/css/bootstrap.min.css';

import {BrowserRouter as Router, Routes, Route, Navigate} from "react-router-dom";

function App() {
  return (

    <>
    <Router>
      <div>
      <Routes>
        <Route path='/' element={<Navigate to ='/login'/>}/>
        <Route path='/search' element={<Navigate to ='/home'/>}/>
        <Route path='*' element={<WrongPage/>}/>
        <Route path='/login' element={<LoginPage/>}/>
        <Route path='/home' element={<HomePage/>}/>
        <Route path='/admin' element={<AdminPage/>}/>
        <Route path='/watcher/:picture' element={<WatcherPage/>}/>
        <Route path='/search/:title' element={<SearchPage/>}/>
      </Routes>
      </div>
    </Router>
  </>

  );
}

export default App;
