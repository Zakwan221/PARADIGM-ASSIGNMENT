{- Smart University Management System - Part A
   Functional Programming (Haskell): Student Grade Analysis
   Data is read from students_grades.txt (exported from database: students + enrollment). -}

module Main where

import System.Environment (getArgs)
import System.IO (readFile)

-- Student record: (Name, [(Subject, Grade)])
type StudentRecord = (String, [(String, Int)])

-- Parse one line: "Name\tcourse1:grade1,course2:grade2"
parseLine :: String -> StudentRecord
parseLine line =
  case span (/= '\t') line of
    (name, _ : rest) ->
      let grades = parseGrades rest
      in (name, grades)
    (name, _) -> (name, [])

parseGrades :: String -> [(String, Int)]
parseGrades [] = []
parseGrades s =
  let (pair, rest) = case span (/= ',') s of
        (p, ',' : r) -> (p, r)
        (p, r)       -> (p, r)
  in if null pair then [] else
       let (code, restCode) = span (/= ':') pair
           gradeStr = drop 1 restCode
           grade = if null gradeStr then 0 else read gradeStr
       in (code, grade) : parseGrades rest

-- Load students from file (exported from database)
loadStudents :: FilePath -> IO [StudentRecord]
loadStudents path = do
  content <- readFile path
  let fileLines = filter (not . null) (map (dropWhile (== ' ')) (lines content))
  return (map parseLine fileLines)

-- Calculate average grade for a list of (Subject, Grade) pairs
averageGrade :: [(String, Int)] -> Double
averageGrade grades
  | null grades = 0.0
  | otherwise   = fromIntegral (sum (map snd grades)) / fromIntegral (length grades)

-- Get each student's average grade: (Name, Average)
studentAverages :: [StudentRecord] -> [(String, Double)]
studentAverages = map (\(name, grades) -> (name, averageGrade grades))

-- Identify students with distinction (average > 80)
studentsWithDistinction :: [StudentRecord] -> [(String, Double)]
studentsWithDistinction = filter (\(_, avg) -> avg > 80.0) . studentAverages

-- Find the top-performing student (highest average)
topPerformingStudent :: [StudentRecord] -> Maybe (String, Double)
topPerformingStudent []
  = Nothing
topPerformingStudent stus
  = Just (maximumBy (\(_, a) (_, b) -> compare a b) (studentAverages stus))

maximumBy :: (a -> a -> Ordering) -> [a] -> a
maximumBy _ [x] = x
maximumBy cmp (x:xs) =
  let m = maximumBy cmp xs
  in if cmp x m == GT then x else m

-- Pretty-print and run all analyses
main :: IO ()
main = do
  args <- getArgs
  let dataFile = case args of
        (f : _) -> f
        _       -> "students_grades.txt"
  putStrLn $ "=== Smart University - Student Grade Analysis (Haskell) ===\n"
  putStrLn $ "Data from: " ++ dataFile ++ " (exported from database)\n"

  students <- loadStudents dataFile
  if null students
    then putStrLn "No student data. Run: python Python_Interface/export_db_for_haskell_prolog.py"
    else do
      putStrLn "1. Each student's average grade:"
      mapM_ (\(name, avg) -> putStrLn ("   " ++ name ++ ": " ++ show (round avg) ++ "%")) $
        studentAverages students
      putStrLn ""

      putStrLn "2. Students with distinction (average > 80):"
      let distinction = studentsWithDistinction students
      if null distinction
        then putStrLn "   None."
        else mapM_ (\(name, avg) -> putStrLn ("   " ++ name ++ ": " ++ show (round avg) ++ "%")) distinction
      putStrLn ""

      putStrLn "3. Top-performing student:"
      case topPerformingStudent students of
        Nothing       -> putStrLn "   No students."
        Just (n, a)   -> putStrLn ("   " ++ n ++ " with average " ++ show (round a) ++ "%")

  putStrLn "\n=== End of analysis ==="
