// akun/utils/KesalahanBanner0032.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0032(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.header.notice') untuk teks");
  // TODO: t('akun.list.title') belum ada terjemahan untuk mitra
  // TODO: t('akun.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("akun.list.action"));
  lines.push(t("akun.detail.hint", { amount: fmtRp(total) }));
  return lines;
}

