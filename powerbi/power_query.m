let
    Source = Csv.Document(
        File.Contents("C:\Users\Krishna Gupta\OneDrive\Desktop\Hcl Prroject\data\student_data.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedData = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"student_id", type text},
            {"name", type text},
            {"class", type text},
            {"attendance", type number},
            {"mathematics", type number},
            {"science", type number},
            {"english", type number},
            {"history", type number},
            {"average_score", type number},
            {"grade", type text},
            {"risk_status", type text},
            {"low_attendance_flag", type text}
        }
    ),
    RemovedErrors = Table.RemoveRowsWithErrors(TypedData),
    AddedStudentKey = Table.AddIndexColumn(RemovedErrors, "student_key", 1, 1, Int64.Type)
in
    AddedStudentKey
