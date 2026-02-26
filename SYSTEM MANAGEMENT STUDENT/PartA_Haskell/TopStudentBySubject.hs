{- Top Student by Subject - Find top-scoring student for a specific subject
   Usage: runhaskell TopStudentBySubject.hs <subject_code>
   Example: runhaskell TopStudentBySubject.hs cs101
-}

import System.Environment (getArgs)
import System.IO (readFile)
import Data.List (intersperse)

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

-- Load students from file
loadStudents :: FilePath -> IO [StudentRecord]
loadStudents path = do
  content <- readFile path
  let fileLines = filter (not . null) (map (dropWhile (== ' ')) (lines content))
  return (map parseLine fileLines)

-- Get grade for a specific subject for a student
getSubjectGrade :: String -> [(String, Int)] -> Maybe Int
getSubjectGrade subjectCode grades =
  case lookup subjectCode grades of
    Just grade -> Just grade
    Nothing    -> Nothing

-- Get all students with grades for a specific subject
allStudentsBySubject :: String -> [StudentRecord] -> [(String, Int)]
allStudentsBySubject subjectCode students =
  [(name, grade) | (name, grades) <- students,
                   Just grade <- [getSubjectGrade subjectCode grades]]

-- Find top student for a specific subject
topStudentBySubject :: String -> [StudentRecord] -> Maybe (String, Int)
topStudentBySubject subjectCode students =
  let studentsWithGrade = allStudentsBySubject subjectCode students
  in if null studentsWithGrade
       then Nothing
       else Just (maximumBy (\(_, g1) (_, g2) -> compare g1 g2) studentsWithGrade)

maximumBy :: (a -> a -> Ordering) -> [a] -> a
maximumBy _ [x] = x
maximumBy cmp (x:xs) =
  let m = maximumBy cmp xs
  in if cmp x m == GT then x else m

-- Sort students by grade (descending)
sortByGradeDesc :: [(String, Int)] -> [(String, Int)]
sortByGradeDesc = sortBy (\(_, g1) (_, g2) -> compare g2 g1)

sortBy :: (a -> a -> Ordering) -> [a] -> [a]
sortBy _ [] = []
sortBy cmp (x:xs) = insertBy cmp x (sortBy cmp xs)

insertBy :: (a -> a -> Ordering) -> a -> [a] -> [a]
insertBy _ x [] = [x]
insertBy cmp x (y:ys)
  | cmp x y == GT = x : y : ys
  | otherwise = y : insertBy cmp x ys

main :: IO ()
main = do
  args <- getArgs
  case args of
    [subjectCode] -> do
      students <- loadStudents "students_grades.txt"
      let allResults = allStudentsBySubject subjectCode students
      if null allResults
        then putStrLn $ "No students found with grade for " ++ subjectCode
        else do
          let sortedResults = sortByGradeDesc allResults
          let topStudent = head sortedResults
          -- Output format: TOP|StudentName|Grade|ALL|Name1|Grade1|Name2|Grade2
          let allParts = concatMap (\(name, grade) -> [name, show grade]) sortedResults
          let allStr = if null allParts then "" else concat (intersperse "|" allParts)
          putStrLn $ "TOP|" ++ fst topStudent ++ "|" ++ show (snd topStudent) ++ "|ALL|" ++ allStr
    _ -> do
      putStrLn "Usage: runhaskell TopStudentBySubject.hs <subject_code>"
      putStrLn "Example: runhaskell TopStudentBySubject.hs cs101"
