<?php
if ($_POST['method'] == 'sendRequest') {
    session_start();
    include "../../../connection/connection.php";

    $student = $_SESSION['user_id'];
    $tutor = $_SESSION['profile_tutor'];

    // Check if student exists in 'students' table
    $checkStudentSql = "SELECT * FROM students WHERE user_id = '$student'";
    $checkStudentResult = mysqli_query($con, $checkStudentSql);
    if (mysqli_num_rows($checkStudentResult) == 0) {
        echo "Error: Student ID '$student' does not exist in students table.";
        exit();
    }

    // Insert request
    $requestSql = "INSERT into request(student_id, tutor_id, status) values('$student','$tutor','sent')";
    $requestResult = mysqli_query($con, $requestSql);
    if ($requestResult) {
        echo "Request Sent";
    } else {
        echo mysqli_error($con);
    }
}
