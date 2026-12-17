import {Col, Container, Image, Row} from 'react-bootstrap';
import './css/pictureRow.css'

const PictureRow = ({row}) => {
    return(
        <Container>
            <Row>
                <Col xs={12} md={3}>
                    <img src={`http://localhost:8000/picture/${row[0]}`} width={200} height={200}></img>
                </Col>
                <Col xs={12} md={3}>
                    <img src={`http://localhost:8000/picture/${row[1]}`} width={200} height={200}></img>
                </Col>
                <Col xs={12} md={3}>
                    <img src={`http://localhost:8000/picture/${row[2]}`} width={200} height={200}></img>
                </Col>
                <Col xs={12} md={3}>
                    <img src={`http://localhost:8000/picture/${row[3]}`} width={200} height={200}></img>
                </Col>
            </Row>

        </Container>
    );
}

export default PictureRow;