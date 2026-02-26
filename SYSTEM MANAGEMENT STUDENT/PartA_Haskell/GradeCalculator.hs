{- Grade Calculator - Command-line tool for calculating grades
   Usage: runhaskell GradeCalculator.hs <score>
   Example: runhaskell GradeCalculator.hs 85
-}

import System.Environment (getArgs)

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

main :: IO ()
main = do
  args <- getArgs
  case args of
    [scoreStr] ->
      case reads scoreStr of
        [(score, "")] ->
          if score >= 0 && score <= 100
            then do
              let (letter, point, status) = calculateGrade score
              putStrLn $ show score ++ " -> " ++ letter ++ " | " ++ show point ++ " | " ++ status
            else putStrLn "Error: Score must be 0-100"
        _ -> putStrLn "Error: Invalid score format"
    _ -> do
      putStrLn "Usage: runhaskell GradeCalculator.hs <score>"
      putStrLn "Example: runhaskell GradeCalculator.hs 85"
