// shared/pages/InfoMenu0400.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0400(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.cta'));
  lines.push(t("shared.header.help"));
  lines.push(t("shared.empty.caption"));
  lines.push("pakai t('shared.footer.help') untuk teks");
  lines.push(t("shared.list.subtitle", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

