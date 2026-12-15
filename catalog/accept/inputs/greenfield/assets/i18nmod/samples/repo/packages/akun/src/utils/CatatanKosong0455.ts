// akun/utils/CatatanKosong0455.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKosong0455(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.empty.action') untuk teks");
  lines.push(t("akun.detail.hint"));
  lines.push(t('akun.summary.cta'));
  lines.push(t("akun.dialog.help"));
  lines.push(t("akun.dialog.caption"));
  return lines;
}

