-- Oracle PL/SQL nümunəsi: aylıq partnyor hesabatının avtomatlaşdırılması.
-- Cədvəllər (contracts, schedule) Oracle-da DATE tipli sütunlarla mövcud olmalıdır.

CREATE TABLE partner_monthly (
    report_month DATE,
    partner_id   NUMBER,
    due_amount   NUMBER(14,2),
    collected    NUMBER(14,2),
    created_at   DATE DEFAULT SYSDATE,
    CONSTRAINT pk_partner_monthly PRIMARY KEY (report_month, partner_id)
);

CREATE OR REPLACE PROCEDURE load_partner_monthly (p_month IN DATE) AS
    v_start DATE := TRUNC(p_month, 'MM');
    v_end   DATE := ADD_MONTHS(TRUNC(p_month, 'MM'), 1);
BEGIN
    -- Təkrar işlədiləndə dublikat yaranmasın
    DELETE FROM partner_monthly WHERE report_month = v_start;

    INSERT INTO partner_monthly (report_month, partner_id, due_amount, collected)
    SELECT v_start, c.partner_id, SUM(s.amount),
           SUM(CASE WHEN s.paid_date IS NOT NULL THEN s.amount ELSE 0 END)
    FROM schedule s
    JOIN contracts c ON c.contract_id = s.contract_id
    WHERE s.due_date >= v_start AND s.due_date < v_end
    GROUP BY c.partner_id;

    COMMIT;
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        RAISE;
END load_partner_monthly;
/

-- Hər ayın 1-i saat 06:00-da əvvəlki ayı yüklə
BEGIN
    DBMS_SCHEDULER.CREATE_JOB(
        job_name        => 'JOB_PARTNER_MONTHLY',
        job_type        => 'PLSQL_BLOCK',
        job_action      => 'BEGIN load_partner_monthly(ADD_MONTHS(SYSDATE, -1)); END;',
        repeat_interval => 'FREQ=MONTHLY;BYMONTHDAY=1;BYHOUR=6;BYMINUTE=0',
        enabled         => TRUE);
END;
/
