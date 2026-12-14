// akun/pages/MenuKosong0307.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKosong0307(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.title'));
  lines.push(t("akun.summary.action", { amount: fmtRp(total) }));
  lines.push(t('akun.detail.title'));
  lines.push(t('akun.footer.title'));
  lines.push(tracker.t('klik'));
  return lines;
}

