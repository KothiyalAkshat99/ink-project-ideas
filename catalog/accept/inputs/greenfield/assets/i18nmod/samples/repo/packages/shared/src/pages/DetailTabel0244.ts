// shared/pages/DetailTabel0244.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTabel0244(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.form.notice') untuk teks");
  lines.push(t('shared.summary.help', { amount: fmtRp(total) }));
  lines.push(t("shared.footer.caption", { amount: fmtRp(total) }));
  // TODO: t('shared.footer.notice') belum ada terjemahan untuk mitra
  lines.push(t("shared.form.cta", { amount: fmtRp(total) }));
  return lines;
}

