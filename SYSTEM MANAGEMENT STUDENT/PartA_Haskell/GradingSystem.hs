{- Smart University Management System - Part A
   Grading System: Calculate letter grade, grade point, and status from numeric score
   Based on Malaysian grading scale:
   A+ (90-100, 4.00, Amat Cemerlang)
   A  (80-89,  4.00, Cemerlang)
   A- (75-79,  3.75, Cemerlang)
   B+ (70-74,  3.50, Kepujian)
   B  (65-69,  3.00, Kepujian)
   B- (60-64,  2.75, Lulus)
   C+ (55-59,  2.50, Lulus)
   C  (50-54,  2.00, Lulus)
   C- (47-49,  1.75, Lulus)
   D+ (44-46,  1.50, Lulus)
   D  (40-43,  1.00, Lulus)
   F  (0-39,   0.00, Gagal)
-}

module GradingSystem where

-- Grade information: (Letter Grade, Grade Point, Status)
type GradeInfo = (String, Double, String)

-- Calculate grade from numeric score (0-100)
calculateGrade :: Int -> GradeInfo
calculateGrade score
  | score >= 90 && score <= 100 = ("A+", 4.00, "Amat Cemerlang")
  | score >= 80 && score <= 89  = ("A",  4.00, "Cemerlang")
  | score >= 75 && score <= 79  = ("A-", 3.75, "Cemerlang")
  | score >= 70 && score <= 74  = ("B+", 3.50, "Kepujian")
  | score >= 65 && score <= 69  = ("B",  3.00, "Kepujian")
  | score >= 60 && score <= 64  = ("B-", 2.75, "Lulus")
  | score >= 55 && score <= 59  = ("C+", 2.50, "Lulus")
  | score >= 50 && score <= 54  = ("C",  2.00, "Lulus")
  | score >= 47 && score <= 49  = ("C-", 1.75, "Lulus")
  | score >= 44 && score <= 46  = ("D+", 1.50, "Lulus")
  | score >= 40 && score <= 43  = ("D",  1.00, "Lulus")
  | score >= 0  && score <= 39  = ("F",  0.00, "Gagal")
  | otherwise                    = ("F",  0.00, "Gagal")  -- Invalid score

-- Get letter grade only
getLetterGrade :: Int -> String
getLetterGrade score = let (letter, _, _) = calculateGrade score in letter

-- Get grade point only
getGradePoint :: Int -> Double
getGradePoint score = let (_, point, _) = calculateGrade score in point

-- Get status only
getStatus :: Int -> String
getStatus score = let (_, _, status) = calculateGrade score in status

-- Format grade info as string (for display/output)
formatGradeInfo :: Int -> String
formatGradeInfo score =
  let (letter, point, status) = calculateGrade score
  in letter ++ " (" ++ show point ++ " - " ++ status ++ ")"

-- Check if grade is passing (>= 50)
isPassing :: Int -> Bool
isPassing score = score >= 50

-- Main function for command-line usage
main :: IO ()
main = do
  putStrLn "=== Smart University - Grading System ===\n"
  putStrLn "Enter scores to calculate grades (or 'q' to quit):"
  loop
  where
    loop = do
      putStr "Score (0-100): "
      input <- getLine
      if input == "q" || input == "quit"
        then putStrLn "\nGoodbye!"
        else case reads input of
          [(score, "")] ->
            if score >= 0 && score <= 100
              then do
                let (letter, point, status) = calculateGrade score
                putStrLn $ "Grade: " ++ letter
                putStrLn $ "Grade Point: " ++ show point
                putStrLn $ "Status: " ++ status
                putStrLn $ "Passing: " ++ (if isPassing score then "Yes" else "No")
                putStrLn ""
                loop
              else do
                putStrLn "Error: Score must be between 0 and 100.\n"
                loop
          _ -> do
            putStrLn "Error: Invalid input. Enter a number between 0-100.\n"
            loop
