// akun/pages/PilihanPanel0490.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanPanel0490(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.header.hint"));
  lines.push("pakai t('akun.error.note') untuk teks");
  lines.push(t("akun.header.notice"));
  lines.push(t("akun.form.hint", { amount: fmtRp(total) }));
  lines.push(t('akun.empty.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.summary.caption', { amount: fmtRp(total) }));
  return lines;
}

