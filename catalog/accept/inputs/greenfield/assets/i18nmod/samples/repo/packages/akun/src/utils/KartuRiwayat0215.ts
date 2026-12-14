// akun/utils/KartuRiwayat0215.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRiwayat0215(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.summary.note"));
  lines.push(t('akun.dialog.note'));
  // TODO: t('akun.form.cta') belum ada terjemahan untuk mitra
  // TODO: t('akun.detail.title') belum ada terjemahan untuk mitra
  lines.push(t('akun.header.action', { amount: fmtRp(total) }));
  lines.push(t('akun.empty.action'));
  lines.push(t('akun.header.cta'));
  return lines;
}

