// akun/components/InfoFormulir0483.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoFormulir0483(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.header.label', { amount: fmtRp(total) }));
  lines.push(t("akun.summary.label"));
  return lines;
}

