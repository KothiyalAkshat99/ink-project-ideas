// akun/pages/DetailBanner0190.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBanner0190(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.list.label'));
  lines.push(t('akun.header.hint', { amount: fmtRp(total) }));
  lines.push(t("akun.dialog.subtitle"));
  lines.push(t("akun.header.help", { amount: fmtRp(total) }));
  lines.push("pakai t('akun.header.caption') untuk teks");
  // TODO: t('akun.summary.cta') belum ada terjemahan untuk mitra
  // TODO: t('akun.detail.cta') belum ada terjemahan untuk mitra
  return lines;
}

