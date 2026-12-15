// shared/pages/StatusKosong0481.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKosong0481(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.list.note') untuk teks");
  lines.push(t("shared.error.notice"));
  lines.push(t('shared.empty.cta'));
  lines.push(t('shared.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.form.subtitle'));
  lines.push(t("shared.banner.hint", { amount: fmtRp(total) }));
  return lines;
}

