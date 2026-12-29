# Write 10 explanations

For each puzzle, explain to a beginner why the answer is right. Write how you'd say it to a friend.

- 75 words at most.
- Give the key reason. Don't list every case.
- Every step must be true. A knave's statement has to be false.

Handy trick: suppose someone is the opposite of their real role and show what breaks.

Replace each `(write here)` and save.

## 1
<!-- train-0272 -->

- Leo says: "Kira and I are both knaves." (false)
- Kira says: "If I am a knave, then Leo is a knight." (true)

**Answer:** Leo = knave, Kira = knight

**Your explanation:**

Start by assuming Leo is a knight. Then his statement that he and Kira are both knaves would have to be true, which contradicts him being a knight. So Leo must be a knave, making his statement false and Kira a knight. Kira's conditional is true because its starting condition is false.

## 2
<!-- train-0711 -->

- Sam says: "Grace and I are different types." (false)
- Grace says: "Sam is a knight." (false)

**Answer:** Sam = knave, Grace = knave

**Your explanation:**

Grace says Sam is a knight. If Grace were a knight, Sam would be a knight too, but then Sam's statement that they are different types would be false. That is impossible for a knight. Therefore, Grace must be a knave, and her false statement means Sam is a knave too.

## 3
<!-- train-0988 -->

- Rosa says: "James and Jack are the same type." (true)
- James says: "At least one of Jack and me is a knight." (false)
- Jack says: "Rosa and I are both knaves." (false)

**Answer:** Rosa = knight, James = knave, Jack = knave

**Your explanation:**

Start by assuming James is a knight. Then Jack must be a knave, because Jack's statement that he and Rosa are both knaves cannot be true if Jack is a knight. Rosa's statement would then be false, making her a knave. But that makes Jack's statement true, a contradiction. So James and Jack are knaves, and Rosa is a knight.

## 4
<!-- train-0785 -->

- James says: "If Paul is a knight, then I am a knave." (true)
- Iris says: "At least one of James and me is a knight." (true)
- Paul says: "James and Iris are different types." (false)

**Answer:** James = knight, Iris = knight, Paul = knave

**Your explanation:**

Suppose James is a knave. His conditional statement would still be true because its conclusion, that James is a knave, is already true. This is impossible for a knave, so James must be a knight. Iris's statement is then true, making her a knight too. Paul's statement is false, so Paul is a knave.

## 5
<!-- train-0446 -->

- Sam says: "Kobe and I are the same type." (true)
- Hugo says: "Sam and I are both knights." (true)
- Kobe says: "Hugo is a knight." (true)

**Answer:** Sam = knight, Hugo = knight, Kobe = knight

**Your explanation:**

Suppose Sam is a knave. His statement would be false, meaning Kobe and Sam are different types, so Kobe must be a knight. Kobe then truthfully says Hugo is a knight. But Hugo's statement that Sam and he are both knights would be false, creating a contradiction. Therefore, all three must be knights.

## 6
<!-- train-0517 -->

- Quinn says: "If I am a knave, then Mia is a knight." (false)
- Kobe says: "Quinn is a knight." (false)
- Mia says: "Kobe and I are different types." (false)

**Answer:** Quinn = knave, Kobe = knave, Mia = knave

**Your explanation:**

Suppose Quinn is a knight. Then Kobe's statement that Quinn is a knight would be true, so Kobe must be a knight too. Mia's statement that she and Kobe are different types would then be false if she were a knight and true if she were a knave, and both are impossible. Therefore, Quinn must be a knave. His false conditional makes Mia a knave, and Mia's false statement makes Kobe a knave too.

## 7
<!-- train-0549 -->

- Iris says: "Paul and Hugo are different types." (true)
- Paul says: "Iris and I are the same type." (false)
- Hugo says: "At least one of Iris and me is a knight." (true)

**Answer:** Iris = knight, Paul = knave, Hugo = knight

**Your explanation:**

Suppose Iris is a knave. Then Paul and Hugo must be the same type. Paul cannot be a knave, because that would make his statement that he and Iris are the same type true. So Paul and Hugo would both be knights, but then Paul's statement would be false, a contradiction. Therefore, Iris is a knight. Hugo's statement is then true, making him a knight, and Iris's statement means Paul must be a knave.

## 8
<!-- train-1320 -->

- Iris says: "Mia and I are both knights." (true)
- Kobe says: "If I am a knight, then Iris is a knight." (true)
- Mia says: "Iris and Kobe are the same type." (true)

**Answer:** Iris = knight, Kobe = knight, Mia = knight

**Your explanation:**

Suppose Kobe is a knave. His conditional statement would automatically be true because its starting condition, that he is a knight, is false. That is impossible for a knave, so Kobe must be a knight. His statement then means Iris is a knight, and Iris's statement confirms that Mia is a knight too.

## 9
<!-- train-0792 -->

- James says: "Jack is a knight." (false)
- Jack says: "James and I are different types." (false)
- Kira says: "At least one of James and Jack is a knave." (true)

**Answer:** James = knave, Jack = knave, Kira = knight

**Your explanation:**

Suppose James is a knight. Then Jack must be a knight too, but Jack's statement that they are different types would be false. That is impossible for a knight. So James is a knave, and his false statement means Jack is a knave too. Kira's statement is then true, making her a knight.

## 10
<!-- train-0590 -->

- Bob says: "James and Kobe are both knights." (false)
- James says: "If Bob is a knave, then Kobe is a knight." (false)
- Kobe says: "James and I are different types." (false)

**Answer:** Bob = knave, James = knave, Kobe = knave

**Your explanation:**

Suppose Bob is a knight. Then James and Kobe must both be knights, but Kobe's statement that they are different types would be false. So Bob must be a knave. If James were a knight, his conditional would force Kobe to be a knight too, making Kobe's statement false. Therefore, James and Kobe are both knaves.
