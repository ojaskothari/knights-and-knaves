# Write 40 explanations

For each puzzle, explain to a beginner why the answer is right. Write how you'd say it to a friend.

- 75 words at most.
- Give the key reason. Don't list every case.
- Every step must be true. A knave's statement has to be false.
- Don't use the answer as a reason. "Sam's statement is false, so he's a knave" proves nothing unless you first show why it's false.

Handy trick: suppose someone is the opposite of their real role and show what breaks.

Replace each `(write here)` and save.

## 1
<!-- train-0975 -->

- Quinn says: "Finn is a knight." (true)
- Finn says: "Quinn and I are the same type." (true)

**Answer:** Quinn = knight, Finn = knight

**Your explanation:**

Suppose Quinn is a knave. Then Finn must be a knave too, because Quinn's statement that Finn is a knight would be false. But Finn would then be saying something true when he claims they are the same type, which a knave cannot do. So Quinn and Finn must both be knights.

## 2
<!-- train-0098 -->

- Grace says: "If I am a knight, then Leo is a knave." (true)
- Leo says: "Grace and I are both knights." (false)

**Answer:** Grace = knight, Leo = knave

**Your explanation:**

If Grace were a knave, her conditional would automatically be true because its starting condition is false. That's impossible for a knave, so Grace must be a knight. Her statement then means Leo is a knave, making Leo's statement false.

## 3
<!-- train-0560 -->

- Sam says: "If I am a knave, then Ojas is a knight." (false)
- Ojas says: "Sam and I are different types." (false)

**Answer:** Sam = knave, Ojas = knave

**Your explanation:**

If Sam were a knight, Ojas's statement could not fit either role: as a knight, Ojas would have to be a different type from Sam, making him a knave; as a knave, he would have to be the same type, making him a knight. So Sam is a knave. His false conditional then means Ojas is a knave too.

## 4
<!-- train-0559 -->

- Sam says: "Jack is a knave." (false)
- Jack says: "At least one of Sam and me is a knave." (true)

**Answer:** Sam = knave, Jack = knight

**Your explanation:**

If Sam were a knight, Jack would have to be a knave. But then Jack's statement that at least one of them is a knave would be true, which a knave cannot say. So Sam must be a knave and Jack a knight.

## 5
<!-- train-1372 -->

- Ojas says: "Eileen and I are the same type." (true)
- Eileen says: "Ojas and I are both knights." (true)

**Answer:** Ojas = knight, Eileen = knight

**Your explanation:**

Suppose Ojas is a knave. His statement would be false, so Eileen must be a different type and therefore a knight. But Eileen would then be claiming that both of them are knights, which is false. So Ojas must be a knight, and his statement means Eileen is a knight too.

## 6
<!-- train-0495 -->

- Jack says: "James and I are different types." (true)
- James says: "Jack is a knave." (false)

**Answer:** Jack = knight, James = knave

**Your explanation:**

Suppose Jack is a knave. His statement that he and James are different types would be false, meaning they are the same type. James would then also be a knave, but James's statement that Jack is a knave would be true. That's impossible, so Jack is a knight and James is a knave.

## 7
<!-- train-0505 -->

- Paul says: "If I am a knight, then Eileen is a knight." (true)
- Eileen says: "At least one of Paul and me is a knight." (true)

**Answer:** Paul = knight, Eileen = knight

**Your explanation:**

If Paul were a knave, his conditional would automatically be true because its starting condition is false. That's impossible for a knave, so Paul must be a knight. His statement then means Eileen is a knight too, making her statement true.

## 8
<!-- train-0445 -->

- Quinn says: "Ava and I are different types." (false)
- Ava says: "Quinn and I are different types." (false)

**Answer:** Quinn = knave, Ava = knave

**Your explanation:**

Quinn and Ava are making the exact same claim: that they are different types. If Quinn were a knight, Ava would have to be a knave, but Ava would then be making a true statement, which is impossible. So Quinn is a knave, and his false statement means Ava is a knave too.

## 9
<!-- train-0695 -->

- Tara says: "At least one of Ojas and Quinn is a knight." (true)
- Ojas says: "Tara and Quinn are both knights." (true)
- Quinn says: "Ojas and I are the same type." (true)

**Answer:** Tara = knight, Ojas = knight, Quinn = knight

**Your explanation:**

Suppose Quinn is a knave. Then Ojas must be a knight, because Quinn's statement that they are the same type would be false. But Ojas would then be claiming that Tara and Quinn are both knights, which cannot be true. So Quinn is a knight, making Ojas and Tara knights too.

## 10
<!-- train-0217 -->

- Hugo says: "At least one of Jack and me is a knave." (true)
- Jack says: "Hugo is a knave." (false)
- Finn says: "Hugo and Jack are both knights." (false)

**Answer:** Hugo = knight, Jack = knave, Finn = knave

**Your explanation:**

Hugo cannot be a knave because his statement would automatically be true if he were one: at least one of Jack and himself would be a knave. So Hugo is a knight. Jack's statement then makes him a knave, and Finn's statement that Hugo and Jack are both knights makes Finn a knave too.

## 11
<!-- train-1376 -->

- Finn says: "If I am a knight, then Arnav is a knave."
- Leo says: "Finn and I are the same type."
- Arnav says: "Finn and Leo are different types."

**Answer:** Finn = knight, Leo = knight, Arnav = knave

**Your explanation:**

Finn cannot be a knave because his conditional would automatically be true when its starting condition is false. So Finn is a knight, and his statement makes Arnav a knave. Arnav says Finn and Leo are different types; since Arnav is a knave, that claim is false, so Leo must be the same type as Finn—a knight.

## 12
<!-- train-0083 -->

- Rosa says: "If I am a knave, then Tara is a knight."
- Tara says: "Rosa and Ava are different types."
- Ava says: "Tara is a knight."

**Answer:** Rosa = knave, Tara = knave, Ava = knave

**Your explanation:**

Suppose Ava is a knight. Then Tara must be a knight too, meaning Rosa and Ava are different types, so Rosa is a knave. But Rosa's conditional would then be true, which a knave cannot say. Therefore, Ava is a knave, making Tara a knave too. Tara's statement is false, so Rosa and Ava are the same type, making Rosa a knave.

## 13
<!-- train-0499 -->

- Grace says: "Iris and I are the same type."
- Iris says: "At least one of Grace and Bob is a knave."
- Bob says: "Grace and Iris are both knights."

**Answer:** Grace = knave, Iris = knight, Bob = knave

**Your explanation:**

Suppose Grace is a knight. Then Iris must be a knight too, making Bob's claim that they are both knights true. So Bob is a knight. But then Iris's statement that at least one of Grace and Bob is a knave would be false. Therefore, Grace is a knave. Her same-type claim is false, so Iris is a knight. Bob's claim is false, making him a knave.

## 14
<!-- train-1034 -->

- Ojas says: "Leo and I are both knights."
- Tara says: "If Leo is a knight, then Ojas is a knight."
- Leo says: "Tara is a knight."

**Answer:** Ojas = knight, Tara = knight, Leo = knight

**Your explanation:**

Suppose Leo is a knave. Then Tara must be a knave too, because Leo says she is a knight. But Tara's conditional would automatically be true because Leo is a knave, which is impossible for a knave. So Leo is a knight, making Tara a knight. Tara's statement then means Ojas is a knight too.

## 15
<!-- train-0653 -->

- Paul says: "At least one of Jack and me is a knave."
- Ava says: "If Paul is a knave, then Jack is a knight."
- Jack says: "Paul and I are the same type."

**Answer:** Paul = knight, Ava = knight, Jack = knave

**Your explanation:**

Paul cannot be a knave because his statement would automatically be true if he were one: at least one of Jack and himself would be a knave. So Paul is a knight, and his statement means Jack must be a knave. Ava's conditional is automatically true because Paul is a knight, making Ava a knight too.

## 16
<!-- train-0483 -->

- Kobe says: "Arnav and Jack are both knights."
- Arnav says: "Kobe and Jack are different types."
- Jack says: "At least one of Kobe and me is a knight."

**Answer:** Kobe = knave, Arnav = knave, Jack = knave

**Your explanation:**

Suppose Kobe is a knight. Then Arnav and Jack must be knights, but Arnav's statement that Kobe and Jack are different types would be false. So Kobe is a knave. If Jack were a knight, Arnav's statement would be true, making Arnav a knight; then Kobe's statement would also be true, which is impossible. Thus Jack and Arnav are knaves too.

## 17
<!-- train-1090 -->

- Tara says: "Leo is a knave."
- Sam says: "Tara and Leo are the same type."
- Leo says: "If Sam is a knight, then Tara is a knight."

**Answer:** Tara = knave, Sam = knave, Leo = knight

**Your explanation:**

Suppose Tara is a knight. Then Leo must be a knave, but Leo's conditional would automatically be true because Tara is a knight. That's impossible for a knave. So Tara is a knave and Leo is a knight. Leo's conditional then means Sam must be a knave.

## 18
<!-- train-1318 -->

- Paul says: "Ojas is a knave."
- Ojas says: "Paul and I are both knights."
- Ava says: "At least one of Paul and Ojas is a knave."

**Answer:** Paul = knight, Ojas = knave, Ava = knight

**Your explanation:**

Suppose Ojas is a knight. Then his statement means Paul must be a knight too, but Paul would be saying Ojas is a knave, which cannot be true. So Ojas is a knave, making Paul's statement true and Paul a knight. Ava's statement is then true because Ojas is a knave, so Ava is a knight too.

## 19
<!-- train-0007 -->

- Paul says: "Quinn and I are both knights."
- Arnav says: "If Paul is a knight, then Quinn is a knight."
- Quinn says: "Paul and I are the same type."

**Answer:** Paul = knight, Arnav = knight, Quinn = knight

**Your explanation:**

Suppose Paul is a knave. Quinn's statement that they are the same type could not fit either role: if Quinn were a knight, the statement would be false; if Quinn were a knave, it would be true. So Paul must be a knight. His statement then makes Quinn a knight, and Arnav's conditional makes Arnav a knight too.

## 20
<!-- train-0626 -->

- James says: "At least one of Tara and me is a knight."
- Arnav says: "James is a knight."
- Tara says: "James and I are different types."

**Answer:** James = knave, Arnav = knave, Tara = knave

**Your explanation:**

James cannot be a knight because Tara's statement that they are different types would then fail whichever role Tara had: if Tara were a knight, they would be the same type; if she were a knave, they would be different. So James is a knave. His statement is false, so Tara isn't a knight either, and Arnav's statement that James is a knight is false, making Arnav a knave.

## 21
<!-- train-0795 -->

- Kobe says: "If Finn is a knight, then I am a knight."
- Bob says: "Kobe and I are different types."
- Finn says: "Bob and I are the same type."

**Answer:** Kobe = knave, Bob = knight, Finn = knight

**Your explanation:**

Bob must be a knight: if Finn is a knight, Finn's claim that they are the same type makes Bob a knight; if Finn is a knave, his claim must be false, so they are different types and Bob is still a knight. Bob's statement then makes Kobe a knave, and Kobe's false conditional requires Finn to be a knight.

## 22
<!-- train-0734 -->

- Tara says: "Mia is a knight."
- Leo says: "Mia and I are different types."
- Mia says: "Tara and Leo are both knaves."

**Answer:** Tara = knave, Leo = knight, Mia = knave

**Your explanation:**

Suppose Tara is a knight. Then Mia must be a knight too, but Mia would be claiming that Tara and Leo are both knaves, which is impossible. So Tara is a knave, making Mia a knave too. Mia's statement is false, so Tara and Leo aren't both knaves. Tara is one, so Leo must be a knight.

## 23
<!-- train-0346 -->

- James says: "If Iris is a knave, then I am a knight."
- Iris says: "At least one of James and Arnav is a knight."
- Arnav says: "James and Iris are the same type."

**Answer:** James = knight, Iris = knight, Arnav = knight

**Your explanation:**

If Iris were a knave, her statement would be false, so neither James nor Arnav is a knight. Then Arnav would be claiming that James and Iris are the same type, which would be true, impossible for a knave. So Iris is a knight. If James were a knave, Arnav would also be a knave, making Iris's statement false. Therefore, James and Arnav are knights too.

## 24
<!-- train-0388 -->

- Rosa says: "Kira and I are both knights."
- Iris says: "Kira and I are different types."
- Kira says: "At least one of Iris and me is a knight."

**Answer:** Rosa = knave, Iris = knave, Kira = knave

**Your explanation:**

Kira cannot be a knight because Iris's statement that they are different types would be impossible for either role Iris could have. So Kira is a knave, making Iris a knave too. Rosa's statement then means she must be a knave as well.

## 25
<!-- train-0345 -->

- Paul says: "Rosa is a knave."
- Mia says: "If I am a knave, then Rosa is a knave."
- Rosa says: "Paul and Mia are the same type."

**Answer:** Paul = knave, Mia = knave, Rosa = knight

**Your explanation:**

Suppose Paul is a knight. Then Rosa must be a knave. Her statement is false, so Paul and Mia are different types, making Mia a knave. But Mia's conditional would then be true, which a knave cannot say. So Paul is a knave, making Rosa a knight. Rosa's statement then means Mia is a knave too.

## 26
<!-- train-1256 -->

- Leo says: "At least one of Arnav and me is a knave."
- Arnav says: "Leo and Tara are both knaves."
- Tara says: "Leo and Arnav are different types."

**Answer:** Leo = knight, Arnav = knave, Tara = knight

**Your explanation:**

Leo cannot be a knave because his statement would automatically be true if he were one. So Leo is a knight, and his statement means Arnav is a knave. Tara says Leo and Arnav are different types, which is true, so Tara is a knight.

## 27
<!-- train-0253 -->

- Mia says: "Bob is a knight."
- Bob says: "Ava and I are the same type."
- Ava says: "Mia and Bob are both knights."

**Answer:** Mia = knight, Bob = knight, Ava = knight

**Your explanation:**

Suppose Bob is a knave. Then Mia must be a knave too, because she says Bob is a knight. Bob's statement would then be false, so Ava is a knight, but Ava would be claiming that Mia and Bob are both knights, which is impossible. So Bob is a knight, making Mia and Ava knights too.

## 28
<!-- train-0904 -->

- Kobe says: "Eileen is a knight."
- Finn says: "If Kobe is a knave, then I am a knight."
- Eileen says: "Kobe and Finn are different types."

**Answer:** Kobe = knave, Finn = knave, Eileen = knave

**Your explanation:**

Suppose Kobe is a knight. Then Eileen must be a knight too, and her statement means Finn is a knave. But Finn's conditional would automatically be true because Kobe is a knight, which is impossible for a knave. So Kobe is a knave, making Eileen a knave. Eileen's statement is false, so Kobe and Finn are the same type, making Finn a knave too.

## 29
<!-- train-0702 -->

- Ava says: "Kobe and I are the same type."
- Tara says: "If Ava is a knave, then Kobe is a knave."
- Kobe says: "At least one of Ava and me is a knave."

**Answer:** Ava = knave, Tara = knave, Kobe = knight

**Your explanation:**

Kobe cannot be a knave because his statement would automatically be true if he were one. So Kobe is a knight, and his statement is true: at least one of him and Ava is a knave. It isn't Kobe, so it must be Ava. Tara's conditional then has a true starting condition but a false conclusion, so Tara must be a knave too.

## 30
<!-- train-1023 -->

- Arnav says: "At least one of Jack and Eileen is a knave."
- Jack says: "Arnav and I are both knaves."
- Eileen says: "Jack is a knave."

**Answer:** Arnav = knight, Jack = knave, Eileen = knight

**Your explanation:**

Suppose Jack is a knight. Then his statement that he and Arnav are both knaves would contradict him being a knight. So Jack is a knave. Eileen's statement then makes her a knight, and Arnav's statement is true because Jack is a knave, making Arnav a knight too.

## 31
<!-- train-0948 -->

- Paul says: "Rosa and Kira are both knights."
- Rosa says: "If Paul is a knave, then I am a knave."
- Kira says: "Paul and Rosa are the same type."

**Answer:** Paul = knight, Rosa = knight, Kira = knight

**Your explanation:**

If Paul were a knave, Rosa's conditional would not fit either role: if Rosa were a knight, it would be false; if Rosa were a knave, it would be true. Neither works. So Paul must be a knight, meaning Rosa and Kira must be knights too.

## 32
<!-- train-0113 -->

- Leo says: "Mia is a knight."
- Mia says: "At least one of Leo and Eileen is a knight."
- Eileen says: "Leo and I are different types."

**Answer:** Leo = knave, Mia = knave, Eileen = knave

**Your explanation:**

Leo cannot be a knight because Eileen's statement that she and Leo are different types would be impossible for either role Eileen could have. So Leo is a knave, making Mia a knave. Mia's statement is false, so Eileen is a knave too.

## 33
<!-- train-1179 -->

- Mia says: "If James is a knight, then Jack is a knight."
- James says: "Jack and I are the same type."
- Jack says: "James and I are different types."

**Answer:** Mia = knight, James = knave, Jack = knight

**Your explanation:**

James and Jack cannot be the same type: if they were, James's statement that they are the same would be true, while Jack's statement that they are different would be false. That would require James to be a knight and Jack a knave, contradicting them being the same type. So they are different: James is a knave and Jack a knight. Mia's conditional is then true, making her a knight.

## 34
<!-- train-0228 -->

- Kira says: "Jack and I are different types."
- Paul says: "At least one of Kira and me is a knave."
- Jack says: "Kira is a knight."

**Answer:** Kira = knave, Paul = knight, Jack = knave

**Your explanation:**

Suppose Kira is a knight. Her statement would then require Jack to be a knave, but Jack would be saying that Kira is a knight—a true statement, impossible for a knave. So Kira is a knave. Jack's statement is then false, making him a knave, and Paul's statement is true because Kira is a knave, making Paul a knight.

## 35
<!-- train-1099 -->

- Quinn says: "Ava and I are the same type."
- Ava says: "Quinn and Eileen are both knights."
- Eileen says: "If Quinn is a knight, then I am a knight."

**Answer:** Quinn = knight, Ava = knight, Eileen = knight

**Your explanation:**

Suppose Quinn is a knave. Then Ava must be a knight, because Quinn's statement that they are the same type would be false. But Ava would then be claiming that Quinn and Eileen are both knights, which is impossible. So Quinn is a knight, making Ava a knight too. Ava's statement then means Eileen is a knight.

## 36
<!-- train-1419 -->

- James says: "Ojas and Mia are different types."
- Ojas says: "At least one of James and Mia is a knight."
- Mia says: "James and Ojas are both knights."

**Answer:** James = knave, Ojas = knave, Mia = knave

**Your explanation:**

Mia cannot be a knight: her statement would make James and Ojas knights, but then James's statement that Ojas and Mia are different types would be false. So Mia is a knave. Ojas's statement then forces James and Ojas to be the same type; they cannot both be knights, because that would make Mia's statement true. Therefore, James and Ojas are knaves.

## 37
<!-- train-1220 -->

- Rosa says: "At least one of Finn and Kobe is a knight."
- Finn says: "Rosa is a knave."
- Kobe says: "Rosa and I are the same type."

**Answer:** Rosa = knight, Finn = knave, Kobe = knight

**Your explanation:**

Suppose Rosa is a knave. Then Finn must be a knight because his statement that Rosa is a knave would be true. But Rosa's statement would then also be true, which is impossible for a knave. So Rosa is a knight, making Finn a knave. Rosa's statement is true, so at least one of Finn and Kobe is a knight. It isn't Finn, so it must be Kobe.

## 38
<!-- train-0771 -->

- Arnav says: "Hugo and I are different types."
- Mia says: "Arnav is a knave."
- Hugo says: "If Arnav is a knight, then Mia is a knight."

**Answer:** Arnav = knight, Mia = knave, Hugo = knave

**Your explanation:**

Suppose Arnav is a knave. Then Mia must be a knight, because her statement that Arnav is a knave would be true. Hugo's conditional would also automatically be true because Arnav is a knave, making Hugo a knight. But Arnav would then be correctly saying that he and Hugo are different types, which is impossible for a knave. So Arnav is a knight, Mia is a knave, and Hugo is a knave.

## 39
<!-- train-1341 -->

- Rosa says: "Quinn and Iris are both knights."
- Quinn says: "Rosa is a knight."
- Iris says: "Quinn and I are the same type."

**Answer:** Rosa = knight, Quinn = knight, Iris = knight

**Your explanation:**

Suppose Rosa is a knave. Then Quinn must be a knave too, because his statement that Rosa is a knight would be false. But Iris's statement that she and Quinn are the same type would be impossible for either role Iris could have. So Rosa is a knight, making Quinn and Iris knights too.

## 40
<!-- train-0355 -->

- Grace says: "Quinn and I are different types."
- Quinn says: "At least one of Grace and Bob is a knight."
- Bob says: "Quinn and I are both knights."

**Answer:** Grace = knave, Quinn = knave, Bob = knave

**Your explanation:**

Quinn cannot be a knight because Grace's statement that they are different types would be impossible for either role Grace could have. If Grace were a knight, they would be the same type; if she were a knave, they would be different. So Quinn is a knave, meaning Grace and Bob must both be knaves.
