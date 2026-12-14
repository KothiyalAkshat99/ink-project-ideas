// akun/components/DialogDaftar0201.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDaftar0201(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.banner.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("akun.header.cta"));
  lines.push(t('akun.error.caption'));
  lines.push(t('akun.footer.note'));
  lines.push("pakai t('akun.detail.subtitle') untuk teks");
  lines.push(t('akun.summary.caption'));
  lines.push(t("akun.list.cta"));
  return lines;
}

